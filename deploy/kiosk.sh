#!/bin/bash
#
# The HDMI kiosk (tv/) of a host that runs it, from this checkout (ADR-0520,
# ADR-0527):
#
#   sudo kiosk.sh install  on a host with UNOS and an HDMI output that the kiosk
#                          is made for: its first kiosk, then apply; another
#                          host gets none (exit status 3)
#   sudo kiosk.sh apply    the kiosk image of tv/ of the checked-out commit,
#                          and the host pieces that changed
#   sudo kiosk.sh update   on a host without UNOS (the kitchen PC, the Raspberry
#                          Pi 400): move this checkout to the newest release,
#                          then apply it
#   kiosk.sh key           the name of the kiosk image of tv/ of HEAD, which
#                          release.yml publishes it under
#
# deploy/install.sh runs `install`, and deploy/update.sh runs `apply` last, in a
# systemd unit of its own (unos-kiosk-update-<time>). An image is named by the
# key of tv/ (image_key): on a release, the image of a PC, a BPI-W3 or a
# Raspberry Pi is the one that .github/workflows/release.yml published for that
# key; the K1's, and any between two releases, is built here.
# Either comes beside the running one, which plays on. When neither the image
# nor a host piece changed, nothing is written or restarted. Otherwise the kiosk
# restarts once, and when it does not stay up, the old image and host pieces
# come back. No test of this script sees the picture: a change of tv/ is looked
# at on each host's display before its tag.
#
# A host without UNOS gets its first kiosk by hand (tv/AGENTS.md).
#

set -euo pipefail

# A release's tag, v<x.y.z> without leading zeros. update.sh has the same.
RELEASE_TAG='^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'
CHECKOUT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
# UNOS's checkout on a host that has UNOS. update.sh has the same.
UNOS_INSTALL_DIR="${UNOS_INSTALL_DIR:-/opt/unos}"
# Where release.yml publishes the kiosk's images of a release:
# <registry>/unos-kiosk-<recipe>:<key of tv/> (ADR-0527). install.sh and
# update.sh have the same.
UNOS_REGISTRY="${UNOS_REGISTRY:-ghcr.io/und3f1ned}"
# The host's root: a folder in the tests.
HOST=""
# In RAM, where only root can create files: the working folder and the lock.
RUN_DIR=/run
IMAGE=unos-kiosk
SERVICE=unos-kiosk.service
CONTAINER=unos-kiosk
# Seconds a build or a pull may take: a full build takes up to 12 minutes
# (ADR-0520).
BUILD_TIMEOUT=7200
# The new kiosk stays when it runs without a break for STEADY seconds within
# STEADY_LIMIT: the host script waits up to 15 s for the K1's sound card.
STEADY=60
STEADY_LIMIT=180

# Set while it runs: the working folder, with tv/ of the commit, the recipe and
# the key of that tv/ (image_key), and the commit's release (v1.2.0, or what git describe
# says between two); the images to go back to and of unos-kiosk:previous, and the
# new one; the host pieces that differ; the service's state before.
WORK=""
RECIPE=""
KEY=""
VERSION=""
OLD_IMAGE=""
PREVIOUS_IMAGE=""
NEW_IMAGE=""
CHANGED=()
STATE=""
# Whether the host is between two kiosks, and whether a signal ended the run.
CHANGING=""
STOPPED=""
# Whether the run installs the host's first kiosk (install).
FIRST=""
# Whether the run before was cut off with a kiosk that nobody had seen stay up.
UNFINISHED=""

log() { echo "kiosk: $*"; }
warn() { echo "kiosk: $*" >&2; }
fail() {
    warn "$*"
    exit 1
}

check_root() { [ "$EUID" -eq 0 ] || fail "this script must be run as root"; }

# The newest release among the tags on standard input, one per line: by
# version (v1.10.0 after v1.9.0). update.sh has the same.
newest_release() {
    grep -E "$RELEASE_TAG" | sort -V | tail -n 1
}

# The image recipe of this host, by the devices that tv/unos-kiosk-host.sh tells
# the hosts apart by.
recipe() {
    if [ -e "$HOST/dev/mpp_service" ]; then
        echo Dockerfile.rk3588
    elif compgen -G "$HOST/dev/dri/by-path/pci-*-card" > /dev/null; then
        echo Dockerfile.x86
    elif compgen -G "$HOST/dev/dri/by-path/platform-*v3d-render" > /dev/null; then
        echo Dockerfile.bcm2711
    else
        echo Dockerfile
    fi
}

# The name of the kiosk's image of tv/ of HEAD: the hash of the listing of
# tv/ (git ls-tree) without what tv/.dockerignore keeps out of every image's
# build. A host and release.yml's job kiosk name an image so (ADR-0527): a
# change of tv/AGENTS.md, of the host's own files or of a host piece makes no
# new image, which every PC, W3 and Pi would pull, and restart for. Each line
# of tv/.dockerignore names a file or a folder of tv/ itself, or is a comment.
image_key() {
    local ignored
    ignored=$(git -C "$CHECKOUT" show HEAD:tv/.dockerignore)
    git -C "$CHECKOUT" ls-tree -r HEAD:tv |
        awk -F '\t' '
            FILENAME == ARGV[1] { skip[$0] = 1; next }
            { top = $2; sub("/.*", "", top) }
            !(top in skip)' <(printf '%s\n' "$ignored") - |
        git hash-object --stdin
}

# Whether the host has UNOS: its unit, also while UNOS is stopped.
has_unos() { [ -e "$HOST/etc/systemd/system/unos.service" ]; }

# Whether the recipe is a board's, whose system disk is a chip that wears with
# every write (ADR-0214): the BPI-F3's or the BPI-W3's.
on_a_board() { [ "$RECIPE" = Dockerfile ] || [ "$RECIPE" = Dockerfile.rk3588 ]; }

# The folder in tv/ of the host's own files, on a host without UNOS: the kitchen
# PC's (ADR-0513) and the Raspberry Pi 400's (ADR-0521). A host with UNOS has
# none: it neither suspends nor changes its boot for the kiosk (ADR-0527).
own_files() {
    has_unos && return 0
    case $RECIPE in
        Dockerfile.x86) echo pc ;;
        Dockerfile.bcm2711) echo pi ;;
    esac
}

# The host pieces: the file in tv/, its mode and where it is installed. The
# kitchen PC's Power is its logind's, which suspends it, so it gets no rule for
# the remote's (ADR-0513); every other host turns the screen off with it.
pieces() {
    echo "unos-kiosk-host.sh 0755 /usr/local/sbin/unos-kiosk"
    echo "unos-kiosk.service 0644 /etc/systemd/system/unos-kiosk.service"
    [ "$(own_files)" = pc ] || echo "unos-kiosk-power.rules 0644 /etc/udev/rules.d/72-unos-kiosk-power.rules"
}

# Whether the host's device tree names the SoC of the extended regular
# expression $1.
soc() {
    [ -r "$HOST/proc/device-tree/compatible" ] && tr '\0' '\n' < "$HOST/proc/device-tree/compatible" | grep -qxE "$1"
}

# Whether a graphics card of the host is Intel's: the PC's image has Intel's
# drivers alone (ADR-0513).
intel_graphics() {
    local vendor
    for vendor in "$HOST"/sys/class/drm/card[0-9]*/device/vendor; do
        [ "$(cat "$vendor" 2> /dev/null)" != 0x8086 ] || return 0
    done
    return 1
}

# The architecture of the recipe's image, as Docker names it.
recipe_arch() {
    case $RECIPE in
        Dockerfile) echo riscv64 ;;
        Dockerfile.x86) echo amd64 ;;
        *) echo arm64 ;;
    esac
}

# Whether the kiosk is made for this host (ADR-0527): an HDMI output, the
# hardware its recipe's image is for (a SpacemiT K1, an RK3588 with the vendor
# kernel's Mali driver, kbase, which libmali needs, a Raspberry Pi 4, or a PC
# with Intel graphics), and a Docker of the image's architecture: a Pi 4 with a
# 32-bit system has none.
made_for_this_host() {
    compgen -G "$HOST/sys/class/drm/card*-HDMI-A-*" > /dev/null || return 1
    case $RECIPE in
        Dockerfile) soc 'spacemit,k1(-x)?' ;;
        Dockerfile.rk3588) soc 'rockchip,rk3588s?' && [ -e "$HOST/dev/mali0" ] ;;
        Dockerfile.x86) intel_graphics ;;
        Dockerfile.bcm2711) soc 'brcm,bcm2711' ;;
    esac || return 1
    [ "$(docker version --format '{{.Server.Arch}}' 2> /dev/null)" = "$(recipe_arch)" ]
}

# Whether the image comes from the registry: on a release, for the recipes that
# release.yml publishes, all but the K1's, whose PowerVR libraries may not be
# (ADR-0520). Between two releases, as on a branch that a host tries before its
# tag, nothing of that tv/ is published.
published() {
    [[ $VERSION =~ $RELEASE_TAG ]] && [ "$RECIPE" != Dockerfile ]
}

# The image of the registry for this recipe and key.
registry_image() { echo "$UNOS_REGISTRY/unos-kiosk-${RECIPE#Dockerfile.}:$KEY"; }

# The ID of the image $1; nothing when there is none.
image_id() { docker image inspect --format '{{.Id}}' "$1" 2> /dev/null || true; }

# Whether Docker keeps its images on the filesystem of the host's root: the
# folder of its images is its data root or, with the containerd image store,
# containerd's root.
images_on_system_disk() {
    local info root disk
    info=$(docker info --format '{{.DockerRootDir}} {{json .DriverStatus}}') || fail "Docker does not answer. Nothing was changed."
    root=${info%% [*}
    if [[ $info == *io.containerd.snapshotter.v1* ]]; then
        root=$(sed -n "s/^root *= *['\"]\(.*\)['\"].*/\1/p" "$HOST/etc/containerd/config.toml" 2> /dev/null) || true
        root=${root:-/var/lib/containerd}
    fi
    disk=$(disk_of "$root") && [ -n "$disk" ] || fail "cannot tell which disk holds $root. Nothing was changed."
    [ "$disk" = "$(disk_of /)" ]
}
disk_of() { df -P "$1" | awk 'NR == 2 { print $1 }'; }

# The image as unos-kiosk:<key of tv/>, beside unos-kiosk:latest: pulled or
# built.
make_image() {
    # A board's system disk is a chip that wears with every write (ADR-0214):
    # a gigabyte of image, built or pulled. Its Docker is on the pool, but for
    # one that runs from its SD standby (ADR-0486), or that has no pool yet. A
    # PC and a Raspberry Pi keep it on their one disk.
    if on_a_board && images_on_system_disk; then
        if [ -n "$FIRST" ]; then
            fail "Docker keeps its images on the system disk here, where no kiosk image goes (ADR-0520). Once Docker keeps them on a pool, run: sudo $CHECKOUT/deploy/kiosk.sh install"
        fi
        fail "Docker keeps its images on the system disk here, where no kiosk image goes (ADR-0520). The old kiosk stays."
    fi
    if published; then pull; else build; fi
}

# The image that release.yml published for this tv/, under the name of its key
# alone, as a build's: the next run finds it by that name. No build instead of
# a pull that fails: a PC takes half an hour for it.
pull() {
    local ref
    ref=$(registry_image)
    log "pulling $ref (the kiosk runs on meanwhile)"
    timeout --foreground --kill-after=30 "$BUILD_TIMEOUT" docker pull --quiet "$ref" > /dev/null ||
        fail "could not pull $ref (the error is above). The old kiosk stays."
    docker image tag "$ref" "$IMAGE:$KEY"
    docker image rm "$ref" > /dev/null
}

# Build the image as unos-kiosk:<key of tv/>.
build() {
    log "building $IMAGE from $RECIPE (the kiosk runs on meanwhile)"
    # Without an attestation, whose time would give every build an ID of its
    # own; with the default builder and buildx's records in RAM, not below
    # root's home. --foreground: Ctrl+C reaches the build.
    local command=(timeout --foreground --kill-after=30 "$BUILD_TIMEOUT"
        docker build -f "$WORK/tv/$RECIPE" -t "$IMAGE:$KEY" "$WORK/tv")
    export BUILDX_NO_DEFAULT_ATTESTATIONS=1 BUILDX_CONFIG="$WORK/buildx"
    if [ -t 1 ]; then
        "${command[@]}" || fail "the build failed. The old kiosk stays."
    elif ! "${command[@]}" > "$WORK/build.log" 2>&1; then
        # A unit's output goes to the journal, on the system disk: the end of a
        # failed build alone.
        tail -n 40 "$WORK/build.log" >&2
        fail "the build failed (its last lines are above). The old kiosk stays."
    fi
}

# The file $1 as $3 with the mode $2, whole at any moment: the host script is
# read while it runs.
put() {
    install -m "$2" "$1" "$3.unos-new" && mv -f "$3.unos-new" "$3"
}

restart_kiosk() {
    systemctl daemon-reload &&
        udevadm control --reload &&
        # A unit past its StartLimitBurst does not start without it.
        { systemctl reset-failed "$SERVICE" 2> /dev/null || true; } &&
        systemctl restart "$SERVICE"
}

# What runs now: the service's run and, with a display connected, its
# container. It fails when one of them does not run.
running() {
    local service container=""
    service=$(systemctl show --property=ActiveState --property=InvocationID "$SERVICE") || return 1
    [[ $service == *ActiveState=active* ]] || return 1
    if grep -qs '^connected' "$HOST"/sys/class/drm/card*-HDMI-A-*/status; then
        container=$(docker inspect --format '{{if .State.Running}}{{.Id}}{{end}}' "$CONTAINER" 2> /dev/null) || return 1
        [ -n "$container" ] || return 1
    fi
    echo "$service $container"
}

# Whether the kiosk stays up: the same run and the same container for STEADY
# seconds. The service starts a container that ends again and again.
stays_up() {
    local now before="" since=$SECONDS end=$((SECONDS + STEADY_LIMIT))
    while [ "$SECONDS" -lt "$end" ]; do
        sleep 5
        now=$(running) || now=""
        if [ -z "$now" ] || [ "$now" != "$before" ]; then
            before=$now since=$SECONDS
        elif [ $((SECONDS - since)) -ge "$STEADY" ]; then
            return 0
        fi
    done
    return 1
}

# The old image and host pieces, after a kiosk that did not stay up, an error
# or a signal on the way.
# shellcheck disable=SC2329 # finish, the EXIT trap, runs it
put_back() {
    local file mode path
    warn "putting the old kiosk back"
    if [ -n "$OLD_IMAGE" ]; then
        docker image tag "$OLD_IMAGE" "$IMAGE:latest"
        if [ -n "$PREVIOUS_IMAGE" ]; then
            docker image tag "$PREVIOUS_IMAGE" "$IMAGE:previous"
        elif [ "$NEW_IMAGE" != "$OLD_IMAGE" ]; then
            docker image rm "$IMAGE:previous" > /dev/null
        fi
    fi
    for path in ${CHANGED[@]+"${CHANGED[@]}"}; do
        read -r file mode path <<< "$path"
        if [ -e "$WORK/old/$file" ]; then
            put "$WORK/old/$file" "$mode" "$HOST$path"
        else
            rm -f "$HOST$path"
        fi
    done
    [ "$STATE" = inactive ] || restart_kiosk
    # The image's container is gone now.
    if [ -n "$OLD_IMAGE" ] && [ "$NEW_IMAGE" != "$OLD_IMAGE" ]; then
        docker image rm "$IMAGE:$KEY" > /dev/null
    fi
    # A signal leaves no time to look: a stop of the unit kills it in the end.
    [ "$STATE" != inactive ] && [ -z "$STOPPED" ] || return 0
    if stays_up; then
        docker image rm "$IMAGE:unchecked" > /dev/null
        warn "The old kiosk runs again"
    else
        warn "the old kiosk does not stay up either: systemctl status $SERVICE"
    fi
}

# shellcheck disable=SC2329 # the EXIT trap of apply runs it
finish() {
    local status=$?
    trap '' INT TERM HUP PIPE
    set +e
    if [ -n "$CHANGING" ]; then
        put_back
        [ "$status" -ne 0 ] || status=1
    fi
    rm -rf "$WORK"
    exit "$status"
}

# The own files of a PC (tv/pc/) or a Raspberry Pi (tv/pi/) change its boot,
# power and updates, and are installed by hand (ADR-0513, ADR-0516, ADR-0521):
# those that differ are named. Each says in its text where it is installed.
name_own_files() {
    local own file path
    own=$(own_files)
    [ -n "$own" ] || return 0
    for file in "$WORK/tv/$own"/*; do
        path=$(sed -n 's/.*Installed as \(\/[^ ,]*\).*/\1/p' "$file")
        path=${path%.}
        cmp -s "$file" "$HOST$path" || log "differs from tv/$own/${file##*/}, install it by hand: $path"
    done
}

# The images of earlier runs: their names, which are keys of tv/, but for that
# of unos-kiosk:previous, for the way back; and the image that unos-kiosk:previous
# named before, once nothing names it. No `docker image prune`: it would take
# the images without a name of everything else.
drop_old_images() {
    local tag previous
    previous=$(image_id "$IMAGE:previous")
    for tag in $(docker image ls --format '{{.Tag}}' "$IMAGE"); do
        if [[ $tag =~ ^[0-9a-f]{40}$ ]] && [ "$tag" != "$KEY" ] && [ "$(image_id "$IMAGE:$tag")" != "$previous" ]; then
            docker image rm "$IMAGE:$tag" > /dev/null || true
        fi
    done
    [ -n "$PREVIOUS_IMAGE" ] || return 0
    tag=$(docker image inspect --format '{{join .RepoTags " "}}' "$PREVIOUS_IMAGE" 2> /dev/null) || return 0
    [ -n "$tag" ] || docker image rm "$PREVIOUS_IMAGE" > /dev/null || true
}

apply() {
    local file mode path
    # One at a time: a second one waits, then finds its own commit's tv/.
    umask 077
    exec 9>> "$RUN_DIR/unos-kiosk.lock"
    umask 022
    flock 9
    WORK=$(mktemp -d "$RUN_DIR/unos-kiosk.XXXXXX")
    trap finish EXIT
    trap 'STOPPED=1; exit 1' INT TERM HUP

    # The commit's files, not those of the folder, with the modes of a
    # checkout: they are part of the image.
    VERSION=$(git -C "$CHECKOUT" describe --tags --always)
    KEY=$(image_key)
    git -C "$CHECKOUT" -c tar.umask=0022 archive HEAD tv | tar -x -C "$WORK"
    RECIPE=$(recipe)

    # unos-kiosk:unchecked is the image to go back to while the new kiosk has not
    # been seen to stay up. One that is here already: the power or Docker went
    # before the run before had its verdict.
    OLD_IMAGE=$(image_id "$IMAGE:unchecked")
    [ -z "$OLD_IMAGE" ] || UNFINISHED=1
    [ -n "$UNFINISHED" ] || OLD_IMAGE=$(image_id "$IMAGE:latest")
    PREVIOUS_IMAGE=$(image_id "$IMAGE:previous")
    # An image has the name of the tv/ it was built from, so an unchanged tv/
    # builds nothing, also once Docker has dropped the build's cache.
    NEW_IMAGE=$(image_id "$IMAGE:$KEY")
    if [ -z "$NEW_IMAGE" ]; then
        make_image
        NEW_IMAGE=$(image_id "$IMAGE:$KEY")
    fi
    while read -r file mode path; do
        cmp -s "$WORK/tv/$file" "$HOST$path" || CHANGED+=("$file $mode $path")
    done < <(pieces)

    if [ "$NEW_IMAGE" = "$OLD_IMAGE" ] && [ ${#CHANGED[@]} -eq 0 ] && [ -z "$UNFINISHED" ]; then
        drop_old_images
        name_own_files
        log "the kiosk of $VERSION is what is installed: nothing to restart"
        return 0
    fi

    STATE=$(systemctl show --property=ActiveState --value "$SERVICE")
    mkdir "$WORK/old"
    for path in ${CHANGED[@]+"${CHANGED[@]}"}; do
        read -r file mode path <<< "$path"
        [ ! -e "$HOST$path" ] || cp -p "$HOST$path" "$WORK/old/$file"
    done
    docker image tag "${OLD_IMAGE:-$NEW_IMAGE}" "$IMAGE:unchecked"
    CHANGING=1
    if [ -n "$OLD_IMAGE" ] && [ "$NEW_IMAGE" != "$OLD_IMAGE" ]; then
        docker image tag "$OLD_IMAGE" "$IMAGE:previous"
    fi
    docker image tag "$IMAGE:$KEY" "$IMAGE:latest"
    for path in ${CHANGED[@]+"${CHANGED[@]}"}; do
        read -r file mode path <<< "$path"
        log "installing $path"
        put "$WORK/tv/$file" "$mode" "$HOST$path"
    done
    if [ "$STATE" = inactive ]; then
        systemctl daemon-reload
        udevadm control --reload
        [ -n "$FIRST" ] || log "$SERVICE is stopped and stays so"
    else
        log "restarting $SERVICE"
        restart_kiosk
        stays_up || fail "the kiosk of $VERSION does not stay up (journalctl -u $SERVICE)"
    fi
    CHANGING=""
    docker image rm "$IMAGE:unchecked" > /dev/null
    drop_old_images
    name_own_files
    log "the kiosk of $VERSION is installed"
}

# On a host without UNOS nothing runs update.sh: this checkout goes to the
# newest release of origin, whose own kiosk.sh applies it.
update() {
    local tags tag
    if [ "$CHECKOUT" = "$UNOS_INSTALL_DIR" ] || has_unos; then
        fail "this host has UNOS: deploy/update.sh or System > Updates brings its kiosk with it. Nothing was changed."
    fi
    [ -z "$(git -C "$CHECKOUT" status --porcelain)" ] || fail "$CHECKOUT has local changes. Nothing was changed."
    tags=$(git -C "$CHECKOUT" ls-remote --tags --refs origin 'v*') || fail "could not ask origin for its releases. Nothing was changed."
    tag=$(awk -F 'refs/tags/' '{ print $2 }' <<< "$tags" | newest_release) || fail "origin has no release. Nothing was changed."
    git -C "$CHECKOUT" fetch --quiet --no-tags origin "refs/tags/$tag:refs/tags/$tag" || fail "could not fetch $tag. Nothing was changed."
    git -C "$CHECKOUT" cat-file -e "refs/tags/$tag:deploy/kiosk.sh" 2> /dev/null ||
        fail "the newest release, $tag, is older than this script. Nothing was changed."
    git -C "$CHECKOUT" -c advice.detachedHead=false checkout --quiet --detach "refs/tags/$tag"
    exec "$CHECKOUT/deploy/kiosk.sh" apply
}

# The first kiosk of a host with UNOS (install.sh, ADR-0527), or the next one of
# a host that has it. Exit status 3: the kiosk is not made for this host.
first_kiosk() {
    has_unos || fail "this host has no UNOS: its first kiosk is installed by hand (tv/AGENTS.md). Nothing was changed."
    RECIPE=$(recipe)
    if ! made_for_this_host; then
        log "no HDMI kiosk for this host: it is made for a host with an HDMI output and a SpacemiT K1, a Rockchip RK3588 with the vendor kernel's Mali driver, a Raspberry Pi 4 or Intel graphics"
        exit 3
    fi
    [ -e "$HOST/etc/systemd/system/$SERVICE" ] || FIRST=1
    apply
    # It starts its container once a display is connected, and at every boot. A
    # kiosk that was there already is enabled for the boot alone: apply
    # restarted it, or left it stopped as it was.
    if [ -n "$FIRST" ]; then
        systemctl enable --now "$SERVICE"
        log "the kiosk shows on a display connected to HDMI"
    else
        systemctl enable --quiet "$SERVICE"
    fi
}

main() {
    if [ $# -ne 1 ] || [[ $1 != apply && $1 != update && $1 != install && $1 != key ]]; then
        echo "usage: kiosk.sh install|apply|update|key" >&2
        exit 2
    fi
    if [ "$1" = key ]; then
        image_key
        return
    fi
    check_root
    if [ "$1" = install ]; then
        first_kiosk
        return
    fi
    [ -e "$HOST/etc/systemd/system/$SERVICE" ] ||
        fail "this host has no HDMI kiosk (/etc/systemd/system/$SERVICE); tv/AGENTS.md says how it gets one"
    if [ "$1" = apply ]; then apply; else update; fi
}

# One line: bash reads the script while it runs, and an update replaces it.
main "$@"; exit

#!/bin/bash
#
# The HDMI kiosk (tv/) of a host that runs it, from this checkout (ADR-0520):
#
#   sudo kiosk.sh apply    build the kiosk image from tv/ of the checked-out
#                          commit and install the host pieces that changed
#   sudo kiosk.sh update   on a host without UNOS (the kitchen PC, the Raspberry
#                          Pi 400): move this checkout to the newest release,
#                          then apply it
#
# deploy/update.sh runs `apply` last, in a systemd unit of its own
# (unos-kiosk-update-<time>). The image is built beside the running one, which plays
# on. When neither the image nor a host piece changed, nothing is written or
# restarted. Otherwise the kiosk restarts once, and when it does not stay up,
# the old image and host pieces come back. No test of this script sees the
# picture: a change of tv/ is looked at on each host's display before its tag.
#
# A host gets its first kiosk by hand (tv/AGENTS.md).
#

set -euo pipefail

# A release's tag, v<x.y.z> without leading zeros. update.sh has the same.
RELEASE_TAG='^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'
CHECKOUT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
# UNOS's checkout on a host that has UNOS. update.sh has the same.
UNOS_INSTALL_DIR="${UNOS_INSTALL_DIR:-/opt/unos}"
# The host's root: a folder in the tests.
HOST=""
# In RAM, where only root can create files: the working folder and the lock.
RUN_DIR=/run
IMAGE=unos-kiosk
SERVICE=unos-kiosk.service
CONTAINER=unos-kiosk
# Seconds a build may take: a full one takes up to 12 minutes (ADR-0520).
BUILD_TIMEOUT=7200
# The new kiosk stays when it runs without a break for STEADY seconds within
# STEADY_LIMIT: the host script waits up to 15 s for the K1's sound card.
STEADY=60
STEADY_LIMIT=180

# Set while it runs: the working folder, with tv/ of the commit, the recipe and
# the tree of that tv/; the images to go back to and of unos-kiosk:previous, and the
# new one; the host pieces that differ; the service's state before.
WORK=""
RECIPE=""
TREE=""
OLD_IMAGE=""
PREVIOUS_IMAGE=""
NEW_IMAGE=""
CHANGED=()
STATE=""
# Whether the host is between two kiosks, and whether a signal ended the run.
CHANGING=""
STOPPED=""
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

# The folder in tv/ of the host's own files, on a host that is no board of
# UNOS: the PC's (ADR-0513) and the Raspberry Pi's (ADR-0521).
own_files() {
    case $RECIPE in
        Dockerfile.x86) echo pc ;;
        Dockerfile.bcm2711) echo pi ;;
    esac
}

# The host pieces: the file in tv/, its mode and where it is installed. A PC's
# Power is the host's, so it gets no rule for the remote's (ADR-0513).
pieces() {
    echo "unos-kiosk-host.sh 0755 /usr/local/sbin/unos-kiosk"
    echo "unos-kiosk.service 0644 /etc/systemd/system/unos-kiosk.service"
    [ "$RECIPE" = Dockerfile.x86 ] || echo "unos-kiosk-power.rules 0644 /etc/udev/rules.d/72-unos-kiosk-power.rules"
}

# The ID of the image $1; nothing when there is none.
image_id() { docker image inspect --format '{{.Id}}' "$1" 2> /dev/null || true; }

# Whether Docker would build on the filesystem of the host's root: the folder
# of its images is its data root or, with the containerd image store,
# containerd's root.
builds_on_system_disk() {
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

# Build the image as unos-kiosk:<tree of tv/>, beside unos-kiosk:latest.
build() {
    # A board's system disk is a chip that wears with every write (ADR-0214).
    # Its Docker is on the pool, but for one that runs from its SD standby
    # (ADR-0486). A PC and a Raspberry Pi have no pool: their one disk.
    if [ -z "$(own_files)" ] && builds_on_system_disk; then
        fail "Docker keeps its images on the system disk here, where no image is built (ADR-0520). The old kiosk stays."
    fi
    log "building $IMAGE from $RECIPE (the kiosk runs on meanwhile)"
    # Without an attestation, whose time would give every build an ID of its
    # own; with the default builder and buildx's records in RAM, not below
    # root's home. --foreground: Ctrl+C reaches the build.
    local command=(timeout --foreground --kill-after=30 "$BUILD_TIMEOUT"
        docker build -f "$WORK/tv/$RECIPE" -t "$IMAGE:$TREE" "$WORK/tv")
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
        docker image rm "$IMAGE:$TREE" > /dev/null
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

# The images of earlier runs: their names, which are trees of tv/, but for that
# of unos-kiosk:previous, for the way back; and the image that unos-kiosk:previous
# named before, once nothing names it. No `docker image prune`: it would take
# the images without a name of everything else.
drop_old_images() {
    local tag previous
    previous=$(image_id "$IMAGE:previous")
    for tag in $(docker image ls --format '{{.Tag}}' "$IMAGE"); do
        if [[ $tag =~ ^[0-9a-f]{40}$ ]] && [ "$tag" != "$TREE" ] && [ "$(image_id "$IMAGE:$tag")" != "$previous" ]; then
            docker image rm "$IMAGE:$tag" > /dev/null || true
        fi
    done
    [ -n "$PREVIOUS_IMAGE" ] || return 0
    tag=$(docker image inspect --format '{{join .RepoTags " "}}' "$PREVIOUS_IMAGE" 2> /dev/null) || return 0
    [ -n "$tag" ] || docker image rm "$PREVIOUS_IMAGE" > /dev/null || true
}

apply() {
    local version file mode path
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
    version=$(git -C "$CHECKOUT" describe --tags --always)
    TREE=$(git -C "$CHECKOUT" rev-parse HEAD:tv)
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
    NEW_IMAGE=$(image_id "$IMAGE:$TREE")
    if [ -z "$NEW_IMAGE" ]; then
        build
        NEW_IMAGE=$(image_id "$IMAGE:$TREE")
    fi
    while read -r file mode path; do
        cmp -s "$WORK/tv/$file" "$HOST$path" || CHANGED+=("$file $mode $path")
    done < <(pieces)

    if [ "$NEW_IMAGE" = "$OLD_IMAGE" ] && [ ${#CHANGED[@]} -eq 0 ] && [ -z "$UNFINISHED" ]; then
        drop_old_images
        name_own_files
        log "the kiosk of $version is what is installed: nothing to restart"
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
    docker image tag "$IMAGE:$TREE" "$IMAGE:latest"
    for path in ${CHANGED[@]+"${CHANGED[@]}"}; do
        read -r file mode path <<< "$path"
        log "installing $path"
        put "$WORK/tv/$file" "$mode" "$HOST$path"
    done
    if [ "$STATE" = inactive ]; then
        systemctl daemon-reload
        udevadm control --reload
        log "$SERVICE is stopped and stays so"
    else
        log "restarting $SERVICE"
        restart_kiosk
        stays_up || fail "the kiosk of $version does not stay up (journalctl -u $SERVICE)"
    fi
    CHANGING=""
    docker image rm "$IMAGE:unchecked" > /dev/null
    drop_old_images
    name_own_files
    log "the kiosk of $version is installed"
}

# On a host without UNOS nothing runs update.sh: this checkout goes to the
# newest release of origin, whose own kiosk.sh applies it.
update() {
    local tags tag
    if [ "$CHECKOUT" = "$UNOS_INSTALL_DIR" ] || [ -e "$HOST/etc/systemd/system/unos.service" ]; then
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

main() {
    if [ $# -ne 1 ] || [[ $1 != apply && $1 != update ]]; then
        echo "usage: kiosk.sh apply|update" >&2
        exit 2
    fi
    check_root
    [ -e "$HOST/etc/systemd/system/$SERVICE" ] ||
        fail "this host has no HDMI kiosk (/etc/systemd/system/$SERVICE); tv/AGENTS.md says how it gets one"
    if [ "$1" = apply ]; then apply; else update; fi
}

# One line: bash reads the script while it runs, and an update replaces it.
main "$@"; exit

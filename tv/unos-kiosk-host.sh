#!/bin/bash
# unos-kiosk: the unos-kiosk image (a menu of YouTube TV and the pools' videos) on the HDMI display while
# one is connected: the BPI-F3's (Dockerfile), the BPI-W3's (Dockerfile.rk3588, either port), a PC's
# with Intel graphics (Dockerfile.x86) or a Raspberry Pi 4's (Dockerfile.bcm2711, either port).
#   unos-kiosk console-off   unbind the framebuffer console, so that the display shows only the player, and
#                       bring a console with its keyboard off to the front (tty63)
#   unos-kiosk console-on    bind it again, and bring back tty1
#   unos-kiosk watch         every 2 s: HDMI connected starts the container, disconnected stops it (another
#                       port connected instead starts it again; on a Raspberry Pi, the port it started
#                       on stays connected until a boot);
#                       a container that exits while connected, or input devices that change
#                       (a remote's dongle plugged in), start it again; on a PC, no display (UNOS_KIOSK_SLEEP_AFTER)
#                       or nothing played and no key (UNOS_KIOSK_IDLE_SLEEP) for that long suspends the host
#   unos-kiosk stop          stop the container
# Installed as /usr/local/sbin/unos-kiosk, run by unos-kiosk.service. With it, unos-kiosk-power.rules as
# /etc/udev/rules.d/72-unos-kiosk-power.rules: a remote's Power turns the screen off (kiosk-keys.py), not
# the NAS.
set -u
IMAGE=${UNOS_KIOSK_IMAGE:-unos-kiosk:latest}
NAME=unos-kiosk
# The sign-in, the cookies and the volume: on the system disk of a host that installed UNOS, pool or none
# (ADR-0527); the boards' and the PCs' own settings name another folder (unos-kiosk.service.d/local.conf).
DATA=${UNOS_KIOSK_DATA:-/var/lib/unos/kiosk}
MEDIA=${UNOS_KIOSK_MEDIA:-/mnt/pools}  # the videos: read-only in the player, without what it hides
MEDIA=${MEDIA%/}
BY=/dev/dri/by-path
V4L=/sys/class/video4linux  # the video devices: a Raspberry Pi's decoders
VC4_HOTPLUG=/sys/module/vc4/parameters/force_hotplug  # a Raspberry Pi's HDMI ports kept connected, a bit each
# A PC's (unos-kiosk.service.d), with nobody logged in (an SSH session): no display connected for
# SLEEP_AFTER seconds (unplugged, the TV's mains off), or nothing played (no sound card's PCM
# running) and no key or move of a remote (kiosk-keys.py: $DATA/input) for IDLE_SLEEP seconds, and the
# host suspends; a key of the remote wakes it. A TV in standby is no sign: the kitchen's SHARP keeps
# HDMI's hot plug, EDID and HDCP as when on, and drops the hot plug for a few seconds only now and
# then, and a remote's Power for the TV is IR, which the PC does not get. After the start and after
# a wake, the display gets at least WAKE_GRACE.
SLEEP_AFTER=${UNOS_KIOSK_SLEEP_AFTER:-}
IDLE_SLEEP=${UNOS_KIOSK_IDLE_SLEEP:-}
WAKE_GRACE=60

log() { echo "unos-kiosk: $*"; }

console() { # console 0|1
  local fb
  for v in /sys/class/vtconsole/vtcon*; do
    grep -q "frame buffer" "$v/name" 2>/dev/null && echo "$1" > "$v/bind"
  done
  # The framebuffer keeps the console's last text, and the display shows it again whenever no player
  # holds it (between two containers, after a wake): black instead
  if [ "$1" = 0 ]; then
    for fb in /dev/fb[0-9]*; do [ -c "$fb" ] && cat /dev/zero > "$fb" 2>/dev/null; done
  fi
  # The console in front while the kiosk shows: tty63, which no getty uses, with its keyboard off
  # (K_OFF), so that the keys of a keyboard or a remote, which Cog reads from their input devices,
  # type nothing into a console's login and neither switch consoles nor reboot (Ctrl+Alt+Del); tty1
  # again after it. Not tty1's keyboard off: systemd turns it on again whenever its getty restarts.
  # KDSKBMODE and VT_ACTIVATE through perl, which every Debian and Ubuntu has (perl-base).
  perl -MFcntl -e 'sysopen(my $vt, "/dev/tty63", O_RDONLY | O_NOCTTY) or exit 1;
    if ($ARGV[0]) { ioctl($vt, 0x4B45, 3); ioctl($vt, 0x5606, 1) } else { ioctl($vt, 0x4B45, 4); ioctl($vt, 0x5606, 63) }' \
    "$1" 2>/dev/null
  return 0 # no framebuffer console is no failure: the service must not restart over it
}

running() { [ "$(docker inspect -f '{{.State.Running}}' "$NAME" 2>/dev/null)" = true ]; }

inputs() { echo /dev/input/event*; }

# The HDMI connector that is connected (its status file), or nothing
connected() { grep -l '^connected' /sys/class/drm/card*-HDMI-A-*/status 2>/dev/null | head -1; }

# The host's IPv4 address and prefix on the interface of its default route (192.0.2.5/24), or
# nothing: kiosk-media.py searches that LAN for the SMB shares that open as guest (ADR-0512).
lan() {
  local dev
  dev=$(ip -4 route show default 2>/dev/null | awk '{for (i = 1; i < NF; i++) if ($i == "dev") { print $(i + 1); exit }}')
  [ -z "$dev" ] || ip -4 -o addr show dev "$dev" scope global 2>/dev/null | awk '{print $4; exit}'
}

# HIDE: the --tmpfs arguments that cover what the player does not show (kiosk-media.py), each folder
# under an empty read-only tmpfs, so that the pages, which run without WebKit's sandbox, read none of
# its files (ADR-0511): every folder named .*, apps, lost+found, restore_* or restored-* down to
# HIDE_DEPTH levels below MEDIA. Docker's data root (ADR-0486), the apps' folders, the snapshots, the
# trash and the iSCSI disks of the volumes are among them, and so are the copies that a restore
# makes at the top of a pool or of a volume, which hold the same deeper down. find's names reach
# the array without a round trip through text, so no name becomes an argument of its own. A name that --tmpfs cannot carry (a ':') or a walk that fails stops the
# start instead of leaving a folder visible: "-", which no path of find's starts with, follows only a
# walk that succeeded.
HIDE_DEPTH=4
HIDE=()
hidden() {
  local d walked='' odd=''
  HIDE=()
  while IFS= read -r -d '' d; do
    case $d in
      -) walked=1 ;;
      *:*) odd=$d ;;
      *) HIDE+=(--tmpfs "/media/${d#"$MEDIA"/}:ro,size=4k") ;;
    esac
  done < <(find "$MEDIA" -mindepth 1 -maxdepth "$HIDE_DEPTH" -type d \
             \( -name '.*' -o -name apps -o -name lost+found -o -name 'restore_*' -o -name 'restored-*' \) \
             -prune -print0 && printf -- '-\0')
  [ -z "$odd" ] || { log "cannot hide $odd" >&2; return 1; }
  [ -n "$walked" ] || { log "cannot list the folders to hide" >&2; return 1; }
}

start() {
  local disp gpu render port n m sound bits conn _
  hidden || return 1
  if [ -e /dev/mpp_service ]; then
    # The RK3588 (the BPI-W3): the display's nodes, the Mali GPU (kbase, with its firmware built
    # in), the VPU (MPP), the 2D engine (RGA), the DMA heaps; the sound of the port that is
    # connected (HDMI-A-N is rockchiphdmiN-1).
    port=$(connected); port=${port%/status}; port=${port##*HDMI-A-}
    set -- --device "$(readlink -f $BY/platform-display-subsystem-card)" \
      --device "$(readlink -f $BY/platform-display-subsystem-render)" --device /dev/mali0 \
      --device /dev/mpp_service --device /dev/rga --device /dev/dma_heap -e UNOS_KIOSK_SOUND=rockchiphdmi$((${port:-1} - 1))
  elif compgen -G "$BY/pci-*-card" >/dev/null; then
    # A PC (Dockerfile.x86: Intel graphics): the GPU's display and render nodes, VA-API decoding on
    # the render node. The sound: UNOS_KIOSK_PC_SOUND (card,device, such as a USB adapter's Audio,0)
    # while that card is there, else the HDMI of Intel's HD Audio card (PCH: its first HDMI PCM,
    # device 3, is the port the display is on). On the kitchen PC (UNOS_KIOSK_POWER=host, its local.conf)
    # Power is the host's: logind suspends the PC (unos-kiosk-pc-power.conf), and the container leaves the
    # key alone; a PC with UNOS turns the screen off, as a board does (ADR-0527).
    for n in "$BY"/pci-*; do set -- "$@" --device "$(readlink -f "$n")"; done
    sound=${UNOS_KIOSK_PC_SOUND:-}
    grep -q "\[${sound%%,*} *\]" /proc/asound/cards 2>/dev/null || sound=PCH,3
    set -- "$@" -e UNOS_KIOSK_SOUND="$sound"
    [ "${UNOS_KIOSK_POWER:-}" != host ] || set -- "$@" -e UNOS_KIOSK_POWER=host
  elif compgen -G "$BY/platform-*v3d-render" >/dev/null; then
    # A Raspberry Pi 4 (Dockerfile.bcm2711): the display's (vc4) and the GPU's (v3d) nodes; the
    # H.264 decoder (bcm2835-codec, none of the codec's encoders and ISPs), and the HEVC decoder
    # (rpi-hevc-dec) with its media controller, through which it takes its requests; the sound of
    # the port that is connected (HDMI-A-N is vc4hdmiN-1).
    for n in "$BY"/platform-*; do set -- "$@" --device "$(readlink -f "$n")"; done
    for n in "$V4L"/video*; do
      case $(cat "$n/name" 2>/dev/null) in
        bcm2835-codec-decode) set -- "$@" --device "/dev/${n##*/}" ;;
        rpi-hevc-dec)
          set -- "$@" --device "/dev/${n##*/}"
          for m in "$n"/device/media*; do [ -e "$m" ] && set -- "$@" --device "/dev/${m##*/}"; done ;;
      esac
    done
    conn=$(connected); port=${conn%/status}; port=${port##*HDMI-A-}
    set -- "$@" -e UNOS_KIOSK_SOUND=vc4hdmi$((${port:-1} - 1))
    # vc4 keeps that port connected until a boot and ignores its hot plug (ADR-0523). A TV that
    # drops the hot plug for a moment, as it comes on, has vc4 forget the port's EDID with it, and
    # a modeset then (the screen turned on) puts the port in DVI mode, which carries no sound, until
    # the next modeset. The port is probed at once after: a hot plug that came back between the
    # check and the write, ignored, would leave it disconnected.
    if [ -n "$conn" ] && bits=$(cat "$VC4_HOTPLUG" 2>/dev/null); then
      { echo $((bits | 1 << (port - 1))) > "$VC4_HOTPLUG" && echo detect > "$conn"; } 2>/dev/null ||
        log "cannot keep HDMI-A-$port connected"
    fi
  else
    # The K1 (the BPI-F3). The GPU's primary node read-only: WebKit needs to see it with the
    # render node, and Cog, unable to open it, takes the display's node.
    disp=$(readlink -f $BY/platform-*display-subsystem-hdmi-card)
    gpu=$(readlink -f $BY/platform-*imggpu-card)
    render=$(readlink -f $BY/platform-*imggpu-render)
    # The HDMI sound card appears a moment after the display does.
    for _ in $(seq 15); do grep -q sndhdmi /proc/asound/cards && break; sleep 1; done
    set -- --device "$disp" --device "$gpu:$gpu:r" --device "$render" \
      --device /dev/video0 --device /dev/dma_heap/linux,cma --device /dev/dma_heap/system
  fi
  set -- "$@" ${HIDE[@]+"${HIDE[@]}"}
  docker rm -f "$NAME" >/dev/null 2>&1
  docker run -d --rm --name "$NAME" --log-opt max-size=5m --log-opt max-file=2 --ulimit core=0 --shm-size 256m \
    "$@" --device /dev/snd --device /dev/input -v /run/udev:/run/udev:ro -v "$DATA:/data" \
    --tmpfs /cache:size=256m -v "$MEDIA:/media:ro" \
    -e WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1 -e "UNOS_KIOSK_LAN=$(lan)" "$IMAGE" >/dev/null
}

# A reboot scheduled within 10 minutes (unattended-upgrades' at 04:00, which unos-kiosk-reboot-wake wakes
# the PC for): no suspend before it
reboot_soon() {
  local usec
  usec=$(sed -n 's/^USEC=//p' /run/systemd/shutdown/scheduled 2>/dev/null)
  [ -n "$usec" ] && [ $((usec / 1000000 - $(date +%s))) -lt 600 ]
}

# A sound card plays (the player's, through ALSA)
playing() { grep -qs '^state: RUNNING' /proc/asound/card*/pcm*p/sub*/status; }

watch() {
  local st prev=- now next=0 seen="" gone woke last active t why
  # YouTube's sign-in: the data folder itself is the kiosk's alone, not the folders above it.
  # shellcheck disable=SC2174
  mkdir -p -m 0700 "$DATA"
  gone=$(date +%s) woke=$gone last=$gone active=$gone
  while :; do
    st=$(connected)
    now=$(date +%s)
    # The clock jumped by more than a turn of the loop takes: back from a suspend, whose grace
    # counts from here, since systemctl suspend returns before the host sleeps. A slow start
    # reads the same, and only puts off a suspend.
    [ $((now - last)) -le 10 ] || woke=$now active=$now
    last=$now
    if [ -n "$IDLE_SLEEP" ]; then
      playing && active=$now
      t=$(stat -c %Y "$DATA/input" 2>/dev/null) && [ "$t" -gt "$active" ] && active=$t
    fi
    if [ -n "$st" ]; then
      gone=$now
      if [ "$st" != "$prev" ]; then
        log "HDMI connected ($(basename "$(dirname "$st")")), starting"; start || log "start failed"
        seen=$(inputs); next=$((now + 10))
      elif [ "$now" -ge "$next" ]; then
        if ! running; then
          log "the player is not running, starting it again"; start || log "start failed"; seen=$(inputs)
        elif [ "$(inputs)" != "$seen" ]; then
          log "input devices changed, restarting"; start || log "start failed"; seen=$(inputs)
        fi
        next=$((now + 10))
      fi
    elif [ -n "$prev" ]; then  # just disconnected, or a container left from before
      running && { log "HDMI disconnected, stopping"; docker stop -t 5 "$NAME" >/dev/null; }
    fi
    why=""
    if [ -n "$SLEEP_AFTER" ] && [ -z "$st" ] && [ $((now - gone)) -ge "$SLEEP_AFTER" ]; then
      why="no display for $((now - gone)) s"
    elif [ -n "$IDLE_SLEEP" ] && [ $((now - active)) -ge "$IDLE_SLEEP" ]; then
      why="nothing played and no key for $((now - active)) s"
    fi
    if [ -n "$why" ] && [ $((now - woke)) -ge "$WAKE_GRACE" ] && [ -z "$(who)" ] && ! reboot_soon; then
      log "$why, suspending"
      systemctl suspend || log "suspend failed"
      woke=$(date +%s) last=$woke active=$woke
    fi
    prev=$st
    sleep 2
  done
}

# Sourced (supervisor/tests/test_tv_kiosk.py), it defines the functions only.
if [ "${BASH_SOURCE[0]}" != "$0" ]; then return 0; fi

case ${1:-} in
  console-off) console 0 ;;
  console-on) console 1 ;;
  watch) watch ;;
  stop) docker stop -t 5 "$NAME" >/dev/null 2>&1; true ;;
  *) echo "usage: unos-kiosk console-off|console-on|watch|stop" >&2; exit 2 ;;
esac

#!/bin/bash
# k1-tv: the k1/cog image (a menu of YouTube TV and the pools' videos) on the HDMI display while
# one is connected: the BPI-F3's (Dockerfile) or the BPI-W3's (Dockerfile.rk3588, either port).
#   k1-tv console-off   unbind the framebuffer console, so that the display shows only the player
#   k1-tv console-on    bind it again
#   k1-tv watch         every 2 s: HDMI connected starts the container, disconnected stops it (another
#                       port connected instead starts it again);
#                       a container that exits while connected, or input devices that change
#                       (a remote's dongle plugged in), start it again
#   k1-tv stop          stop the container
# Installed as /usr/local/sbin/k1-tv, run by k1-tv.service. With it, k1-tv-power.rules as
# /etc/udev/rules.d/72-k1-tv-power.rules: a remote's Power turns the screen off (k1-keys.py), not
# the NAS.
set -u
IMAGE=${K1_TV_IMAGE:-k1/cog:latest}
NAME=k1-tv
DATA=${K1_TV_DATA:-/mnt/pools/data/apps/k1-cog/data}
MEDIA=${K1_TV_MEDIA:-/mnt/pools}  # the videos: read-only in the player, without what it hides
MEDIA=${MEDIA%/}
BY=/dev/dri/by-path

log() { echo "k1-tv: $*"; }

console() { # console 0|1
  for v in /sys/class/vtconsole/vtcon*; do
    grep -q "frame buffer" "$v/name" 2>/dev/null && echo "$1" > "$v/bind"
  done
  return 0 # no framebuffer console is no failure: the service must not restart over it
}

running() { [ "$(docker inspect -f '{{.State.Running}}' "$NAME" 2>/dev/null)" = true ]; }

inputs() { echo /dev/input/event*; }

# The HDMI connector that is connected (its status file), or nothing
connected() { grep -l '^connected' /sys/class/drm/card*-HDMI-A-*/status 2>/dev/null | head -1; }

# HIDE: the --tmpfs arguments that cover what the player does not show (k1-media.py), each folder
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
  local disp gpu render port _
  hidden || return 1
  if [ -e /dev/mpp_service ]; then
    # The RK3588 (the BPI-W3): the display's nodes, the Mali GPU (kbase, with its firmware built
    # in), the VPU (MPP), the 2D engine (RGA), the DMA heaps; the sound of the port that is
    # connected (HDMI-A-N is rockchiphdmiN-1).
    port=$(connected); port=${port%/status}; port=${port##*HDMI-A-}
    set -- --device "$(readlink -f $BY/platform-display-subsystem-card)" \
      --device "$(readlink -f $BY/platform-display-subsystem-render)" --device /dev/mali0 \
      --device /dev/mpp_service --device /dev/rga --device /dev/dma_heap -e K1_TV_SOUND=rockchiphdmi$((${port:-1} - 1))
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
    "$@" --device /dev/snd --device /dev/input -v /run/udev:/run/udev:ro -v "$DATA:/data" -v "$MEDIA:/media:ro" \
    -e WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1 "$IMAGE" >/dev/null
}

watch() {
  local st prev=- now next=0 seen=""
  mkdir -p "$DATA"
  while :; do
    st=$(connected)
    now=$(date +%s)
    if [ -n "$st" ]; then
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
  *) echo "usage: k1-tv console-off|console-on|watch|stop" >&2; exit 2 ;;
esac

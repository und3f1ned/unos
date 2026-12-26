#!/bin/sh
# unos-kiosk in the container: a menu (YouTube TV and the videos) in Cog on the HDMI display, without a compositor.
#   MENU     the start page (default the menu of kiosk-media.py)
#   UA       the user agent: a TV's, or youtube.com/tv redirects to the desktop site
#   REMOTE   a name substring of the remote whose keys remote-keys.py remaps (OK, Back, the mic)
# kiosk-keys.py takes the keys that are not the page's: Home (or Back held) ends Cog, and the loop
# starts it again at the menu; Power turns the screen off (kiosk-blank instead of Cog, while
# /tmp/unos-kiosk/screen-off exists); the volume. The videos are the host's pools, read-only at /media,
# and the shares of the LAN UNOS_KIOSK_LAN that open as guest (kiosk-media.py, ADR-0512). Data (cookies, the
# sign-in, the volume) in /data; the caches (WebKit's, Mesa's shaders, GStreamer's registry) in /cache,
# a tmpfs of the host script's, so that a visit writes nothing more to the host's disk (ADR-0527).
set -u
MENU=${MENU:-http://127.0.0.1:8090/}
UA=${UA:-Mozilla/5.0 (SMART-TV; Linux; Tizen 6.0) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/2.2 Chrome/76.0.3809.146 TV Safari/537.36}
# The sound card, when the host names another than the K1's (the W3's port, the PC's card:
# unos-kiosk-host.sh), and after a comma its device (default 0)
if [ -n "${UNOS_KIOSK_SOUND:-}" ]; then
  card=${UNOS_KIOSK_SOUND%%,*} dev=0
  case $UNOS_KIOSK_SOUND in *,*) dev=${UNOS_KIOSK_SOUND#*,} ;; esac
  case $card in
    # A Raspberry Pi's HDMI (vc4) takes IEC958 subframes only: alsa-lib's hdmi PCM of the card
    # makes them (its cards/vc4-hdmi.conf), from what plug converts the sound to.
    vc4hdmi*) cat > /etc/asound.conf <<EOF
pcm.!default {
    type plug
    slave.pcm "hdmi:CARD=$card,DEV=$dev"
}
ctl.!default {
    type hw
    card $card
}
EOF
      ;;
    *) sed -i "s/card sndhdmi/card $card/; s/device 0/device $dev/" /etc/asound.conf ;;
  esac
fi
# An Intel GPU before Skylake (Gen9), such as a Celeron N3160's HD 400 (ADR-0525): its display
# cannot scan out the Y-tiled buffers that WebKit draws into, which Cog's modeset renderer hands it
# (no frame buffer, a black screen), and Intel's media driver does not know it. Cog's GLES renderer
# then, in 8-bit colour (Mesa's first config is 10-bit, whose frames underran the display, black until
# a reboot), the display's mode up to 1080p60, the i965 driver, and no software VP9 decoder: YouTube
# then serves H.264, which i965 decodes. The PCI IDs of Gen6 to Gen8 (Sandy Bridge to Braswell;
# 0x0a84 is Broxton's, a Gen9).
for gpu in /sys/class/drm/card[0-9]*/device; do
  [ "$(cat "$gpu/vendor" 2>/dev/null)" = 0x8086 ] || continue
  case $(cat "$gpu/device") in
    0x01??|0x04??|0x0a[0-2]?|0x0c??|0x0d??|0x0f??|0x16??|0x22b?)
      export COG_PLATFORM_PARAMS=renderer=gles allow_rgb10_configs=false \
        COG_PLATFORM_DRM_MODE_MAX=1920x1080@60 LIBVA_DRIVER_NAME=i965 \
        GST_PLUGIN_FEATURE_RANK="${GST_PLUGIN_FEATURE_RANK:-},avdec_vp9:NONE,vp9dec:NONE" ;;
  esac
done
python3 /usr/local/bin/remote-keys.py --apply "${REMOTE:-Remote}" || echo "unos-kiosk: no remote remapped" >&2
export XDG_DATA_HOME=/data/share XDG_CACHE_HOME=/cache
# kiosksubs.c's tracer keeps a file's own subtitle streams from WebKit, which joins them in a concat
# element: a film whose first one starts late would never start; and it keeps the level of playbin's empty
# buffer after a jump from WebKit, which now and then left the film standing (ADR-0534). And WebKit streams
# a film from memory instead of buffering all of it in a file on the disk, where a film stayed paused for
# good (ADR-0531).
export GST_TRACERS=kiosksubs WPE_SHELL_DISABLE_MEDIA_DISK_CACHE=1
mkdir -p "$XDG_DATA_HOME" "$XDG_CACHE_HOME" /tmp/unos-kiosk
rm -f /tmp/unos-kiosk/screen-off
# Cog's cursor, for an air mouse (a remote's mouse mode), only with a mouse: it is always on the
# screen, and kiosk-keys.py moves it to the corner when it is not in use. A device with X and Y moves
# that is not an rc-core one (/rc/rc: an HDMI port's CEC, a Raspberry Pi's, or an IR receiver, which
# claim them for a remote's mouse keys).
if awk -v RS= '/\nB: REL=[^\n]*[37bf](\n|$)/ && !/\nS: Sysfs=[^\n]*\/rc\/rc[0-9]/ { found = 1 } END { exit !found }' \
  /proc/bus/input/devices; then export COG_PLATFORM_DRM_CURSOR=1; fi
python3 /usr/local/bin/kiosk-media.py --root /media --lan "${UNOS_KIOSK_LAN:-}" &
python3 /usr/local/bin/kiosk-keys.py &
trap 'trap - TERM INT; kill 0; exit 0' TERM INT
# A video may start with sound however long ago the key that chose it was. WebKit's own rule wants the page
# to load the video within 5 s of a key: on a slow network YouTube is later, and its video stood paused,
# ready to play, until the next key. The feature counts any key pressed in the page before (ADR-0536).
while :; do
  if [ -e /tmp/unos-kiosk/screen-off ]; then
    kiosk-blank &
  else
    cog --platform=drm --user-agent="$UA" --enable-mediasource=true --enable-encrypted-media=false \
      --features=MediaUserGestureInheritsFromDocument --enable-webgl=true \
      --enable-write-console-messages-to-stdout=true --web-extensions-dir=/usr/local/lib/unos-kiosk/ext \
      --webprocess-failure=exit "$MENU" &
  fi
  wait $!
  sleep 1
  # The page's process can outlive a Cog that crashed, and holds the display while it does (the DRM
  # master, by the descriptor it got from a Cog without cog-drm-buffers.patch) and the sound card:
  # the next Cog would draw nothing (ADR-0518).
  pkill -KILL -x WPEWebProcess && sleep 1
done

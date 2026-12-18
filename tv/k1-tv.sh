#!/bin/sh
# k1-tv in the container: a menu (YouTube TV and the videos) in Cog on the HDMI display, without a compositor.
#   MENU     the start page (default the menu of k1-media.py)
#   UA       the user agent: a TV's, or youtube.com/tv redirects to the desktop site
#   REMOTE   a name substring of the remote whose keys remote-keys.py remaps (OK, Back, the mic)
# k1-keys.py takes the keys that are not the page's: Home (or Back held) ends Cog, and the loop
# starts it again at the menu; Power turns the screen off (k1-blank instead of Cog, while
# /tmp/k1-tv/screen-off exists); the volume. The videos are the host's pools, read-only at /media,
# and the shares of the LAN K1_TV_LAN that open as guest (k1-media.py, ADR-0512). Data (cookies, the
# sign-in, the volume) in /data.
set -u
MENU=${MENU:-http://127.0.0.1:8090/}
UA=${UA:-Mozilla/5.0 (SMART-TV; Linux; Tizen 6.0) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/2.2 Chrome/76.0.3809.146 TV Safari/537.36}
# The sound card, when the host names another than the K1's (the W3's port, the PC's card:
# k1-tv-host.sh), and after a comma its device (default 0)
if [ -n "${K1_TV_SOUND:-}" ]; then
  card=${K1_TV_SOUND%%,*} dev=0
  case $K1_TV_SOUND in *,*) dev=${K1_TV_SOUND#*,} ;; esac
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
python3 /usr/local/bin/remote-keys.py --apply "${REMOTE:-Remote}" || echo "k1-tv: no remote remapped" >&2
export XDG_DATA_HOME=/data/share XDG_CACHE_HOME=/data/cache
mkdir -p "$XDG_DATA_HOME" "$XDG_CACHE_HOME" /tmp/k1-tv
rm -f /tmp/k1-tv/screen-off
# Cog's cursor, for an air mouse (a remote's mouse mode), only with a mouse: it is always on the
# screen, and k1-keys.py moves it to the corner when it is not in use. A device with X and Y moves
# that is not an rc-core one (/rc/rc: an HDMI port's CEC, a Raspberry Pi's, or an IR receiver, which
# claim them for a remote's mouse keys).
if awk -v RS= '/\nB: REL=[^\n]*[37bf](\n|$)/ && !/\nS: Sysfs=[^\n]*\/rc\/rc[0-9]/ { found = 1 } END { exit !found }' \
  /proc/bus/input/devices; then export COG_PLATFORM_DRM_CURSOR=1; fi
python3 /usr/local/bin/k1-media.py --root /media --lan "${K1_TV_LAN:-}" &
python3 /usr/local/bin/k1-keys.py &
trap 'trap - TERM INT; kill 0; exit 0' TERM INT
while :; do
  if [ -e /tmp/k1-tv/screen-off ]; then
    k1-blank &
  else
    cog --platform=drm --user-agent="$UA" --enable-mediasource=true --enable-encrypted-media=false \
      --media-playback-requires-user-gesture=false --enable-webgl=true \
      --enable-write-console-messages-to-stdout=true --web-extensions-dir=/usr/local/lib/k1-tv/ext \
      --webprocess-failure=exit "$MENU" &
  fi
  wait $!
  sleep 1
  # The page's process can outlive a Cog that crashed, and holds the display while it does (the DRM
  # master, by the descriptor it got from a Cog without cog-drm-buffers.patch) and the sound card:
  # the next Cog would draw nothing (ADR-0518).
  pkill -KILL -x WPEWebProcess && sleep 1
done

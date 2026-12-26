# Cog (WPE WebKit) for the BPI-F3 (SpacemiT K1) with the K1's VPU and GPU from Bianbu: a menu of
# YouTube TV and a player of the videos on the host's pools (kiosk-media.py, www/).
#  - Debian 13: cog 0.18, WPE WebKit 2.48, GStreamer 1.26 (Bianbu has no WPE);
#  - Bianbu 2.3: the GStreamer plugin spacemitcodec (spacemitdec) with MPP 0.1.6 for the VPU, and
#    the PowerVR userspace (img-gpu-powervr 24.2-6603887, the kernel driver's version) with
#    Bianbu's Mesa (libEGL_mesa, libgbm, pvr_dri) for EGL/GLES and GBM.
# The Bianbu libraries live in /opt/bianbu and win through LD_LIBRARY_PATH; the host needs the
# amvx driver with /lib/firmware/linlon-v52_v76-80-2 and the GPU firmware rgx.*.36.29.52.182
# (in /opt/bianbu/firmware here). The base images are pinned by tag and digest (ADR-0305).

FROM harbor.spacemit.com/bianbu/bianbu:2.3.5@sha256:d7ac5b527dc4523e408c3526309986ac7007c2b328f6c38a3fe951d0ffe4c66e AS bianbu
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      gstreamer1.0-plugins-bad gstreamer1.0-tools mpp img-gpu-powervr \
      libgbm1 libegl-mesa0 libgl1-mesa-dri \
 && rm -rf /var/lib/apt/lists/*
COPY collect-bianbu.sh /usr/local/bin/
RUN sh /usr/local/bin/collect-bianbu.sh /out

# Built against Debian's WPE WebKit, GStreamer and libdrm, the ones the final stage runs: the web
# process extension that runs unos-kiosk's scripts in the pages (kioskext.c: kiosk-page.js; in YouTube
# yt-noads.js, no ads and SponsorBlock, yt-keys.js, the remote's keys, and on a Raspberry Pi
# yt-seek.js, a seek to a keyframe), the audio sink that
# delays the sound to match the pictures and has the remote's volume (kioskaudiosink.c), the
# tracer that keeps a file's own subtitle streams from WebKit (kiosksubs.c), and kiosk-blank, the
# display off while the screen is off (the remote's Power).
FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0 AS native
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc libc6-dev pkgconf libwpewebkit-2.0-dev \
 && rm -rf /var/lib/apt/lists/*
RUN apt-get update \
 && apt-get install -y --no-install-recommends libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev \
 && rm -rf /var/lib/apt/lists/*
RUN apt-get update \
 && apt-get install -y --no-install-recommends libdrm-dev \
 && rm -rf /var/lib/apt/lists/*
COPY kioskext.c kioskaudiosink.c kiosksubs.c kiosk-blank.c /src/
RUN pc=$(pkg-config --list-all | awk '/^wpe-web-process-extension-2/ {print $1; exit}') \
 && test -n "$pc" \
 && gcc -shared -fPIC -O2 -Wall -Werror -o /src/libkioskext.so /src/kioskext.c $(pkg-config --cflags --libs "$pc") \
 && gcc -shared -fPIC -O2 -Wall -Werror -o /src/libgstkioskaudiosink.so /src/kioskaudiosink.c \
      $(pkg-config --cflags --libs gstreamer-1.0 gio-2.0) \
 && gcc -shared -fPIC -O2 -Wall -Werror -o /src/libgstkiosksubs.so /src/kiosksubs.c \
      $(pkg-config --cflags --libs gstreamer-1.0) \
 && gcc -O2 -Wall -Werror -o /src/kiosk-blank /src/kiosk-blank.c $(pkg-config --cflags --libs libdrm)

FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      cog ca-certificates fonts-dejavu-core fonts-noto-core \
      gstreamer1.0-tools gstreamer1.0-plugins-base gstreamer1.0-plugins-good \
      gstreamer1.0-plugins-bad gstreamer1.0-libav gstreamer1.0-alsa gstreamer1.0-gl \
      libegl1 libgles2 libdrm-tests kmscube mesa-utils-bin procps \
 && rm -rf /var/lib/apt/lists/*
COPY --from=bianbu /out/opt/bianbu /opt/bianbu
COPY --from=bianbu /out/usr/lib/libv4l2_linlonv5v7_codec.so /usr/lib/
COPY --from=bianbu /out/deps /tmp/bianbu-deps
COPY pick-deps.sh /usr/local/bin/
RUN sh /usr/local/bin/pick-deps.sh /opt/bianbu /tmp/bianbu-deps && rm -rf /tmp/bianbu-deps

# The VPU rejects VP9 streams with this kernel and firmware (STREAM_NOT_SUPPORTED, and Bianbu's
# own ffmpeg hangs on them too): spacemitdec stops claiming VP9 (its caps name is renamed in the
# plugin, same length), and no other VP9 or AV1 decoder is listed, so that WebKit reports neither
# and YouTube serves H.264, which the VPU decodes.
RUN sed -i 's|video/x-vp9|video/x-vq9|g' /opt/bianbu/gst/libgstspacemitcodec.so \
 && ! grep -q 'video/x-vp9' /opt/bianbu/gst/libgstspacemitcodec.so
# python3-smbc: kiosk-media.py's SMB client of the LAN's shares (ADR-0512)
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-smbc \
 && rm -rf /var/lib/apt/lists/*
# unos-kiosk.sh starts Cog with this feature of WebKit, and Cog exits at once with one that WebKit does not
# know: the build fails then, not the screen (ADR-0536).
RUN cog --features=help | grep -q MediaUserGestureInheritsFromDocument

# Bianbu's EGL, GBM, GLES dispatch and DRI driver first; spacemitdec at the top rank; no AV1 or
# VP9 decoder (above); the software H.264 and H.265 decoders below the hardware one.
ENV LD_LIBRARY_PATH=/opt/bianbu/lib \
    LIBGL_DRIVERS_PATH=/opt/bianbu/dri \
    GST_PLUGIN_PATH=/opt/bianbu/gst:/usr/local/lib/unos-kiosk/gst \
    GST_PLUGIN_FEATURE_RANK=spacemitdec:MAX,avdec_av1:NONE,dav1ddec:NONE,av1dec:NONE,avdec_vp9:NONE,vp9dec:NONE,avdec_h264:MARGINAL,avdec_h265:MARGINAL \
    COG_PLATFORM_NAME=drm
# Sound to the HDMI card, whatever its index (it appears only while a display is connected).
COPY asound.conf /etc/asound.conf
COPY kiosk-check.sh unos-kiosk.sh remote-keys.py kiosk-keys.py kiosk-media.py /usr/local/bin/
COPY www /usr/local/share/unos-kiosk/www
COPY kiosk-page.js yt-noads.js yt-keys.js yt-seek.js /usr/local/share/unos-kiosk/
COPY --from=native /src/libkioskext.so /usr/local/lib/unos-kiosk/ext/
COPY --from=native /src/libgstkioskaudiosink.so /usr/local/lib/unos-kiosk/gst/
COPY --from=native /src/libgstkiosksubs.so /usr/local/lib/unos-kiosk/gst/
COPY --from=native /src/kiosk-blank /usr/local/bin/
CMD ["sh", "/usr/local/bin/unos-kiosk.sh"]

#!/bin/sh
# Prints what the container sees of the board: the hardware decoder, EGL on the GPU, the display.
echo "== GStreamer decoders"
for d in spacemitdec mppvideodec; do
  gst-inspect-1.0 "$d" 2>/dev/null | grep -E 'Long-name|Rank|video/x-' | head -20
done
gst-inspect-1.0 2>/dev/null | grep -iE 'spacemit|rockchipmpp|kmssink|glimagesink'
echo "== EGL (GBM)"
eglinfo -B -p gbm 2>&1 | head -20 || true
echo "== DRM"
for c in /sys/class/drm/card*-*; do echo "$c $(cat "$c/status")"; done

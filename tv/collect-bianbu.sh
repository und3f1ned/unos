#!/bin/sh
# Collects the K1 media and GPU userspace of Bianbu into <out>:
#   <out>/opt/bianbu/{lib,dri,gst,firmware}  the libraries to load first, the DRI drivers,
#                                             the spacemitcodec plugin, the GPU firmware
#   <out>/usr/lib/libv4l2_linlonv5v7_codec.so MPP's VPU backend (MPP opens it by absolute path)
#   <out>/deps                                every library they link, for pick-deps.sh
set -eu
OUT=$1
ML=/usr/lib/riscv64-linux-gnu
B=$OUT/opt/bianbu
mkdir -p "$B/lib" "$B/dri" "$B/gst" "$B/firmware" "$OUT/usr/lib" "$OUT/deps"

cp -L "$ML/gstreamer-1.0/libgstspacemitcodec.so" "$B/gst/"
cp -L "$ML/dri/pvr_dri.so" "$ML/dri/spacemit_dri.so" "$ML/dri/kms_swrast_dri.so" "$ML/dri/swrast_dri.so" "$B/dri/"
cp -L "$ML/libEGL_mesa.so.0" "$ML/libgbm.so.1" "$B/lib/"
for l in "$ML"/libglapi.so.0 "$ML"/libgallium*.so; do [ -e "$l" ] && cp -L "$l" "$B/lib/"; done
for l in /usr/lib/libGLESv1_CM_PVR_MESA.so /usr/lib/libGLESv2_PVR_MESA.so /usr/lib/libPVRScopeServices.so \
         /usr/lib/libsrv_um.so /usr/lib/libusc.so /usr/lib/libglslcompiler.so /usr/lib/libpvr_dri_support.so \
         /usr/lib/libufwriter.so /usr/lib/libsutu_display.so /usr/local/lib/libpvr_mesa_wsi.so; do
  cp -L "$l" "$B/lib/"
done
cp /lib/firmware/rgx.fw.36.29.52.182 /lib/firmware/rgx.sh.36.29.52.182 "$B/firmware/"
cp -L /usr/lib/libv4l2_linlonv5v7_codec.so "$OUT/usr/lib/"
# MPP and whatever else spacemitcodec and the backend link
for f in "$B"/gst/*.so "$B"/dri/*.so "$B"/lib/*.so* "$OUT"/usr/lib/*.so; do ldd "$f"; done \
  | awk '/=> \// {print $3}' | sort -u | while read -r l; do cp -L "$l" "$OUT/deps/"; done
# the MPP plugins that libspacemit_mpp dlopens
for l in /usr/lib/libspacemit_mpp*.so* "$ML"/libspacemit_mpp*.so* /usr/lib/lib*_codec.so; do
  [ -e "$l" ] && cp -L "$l" "$OUT/deps/"
done
# shellcheck disable=SC2012 # a count for the build's log, of library names without newlines
echo "bianbu: $(ls "$B/lib" | wc -l) libs, $(ls "$OUT/deps" | wc -l) deps, $(du -sh "$OUT" | cut -f1)"

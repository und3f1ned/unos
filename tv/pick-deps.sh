#!/bin/sh
# Copies into <bianbu>/lib the libraries from <deps> that Debian does not provide: a library that
# Debian has (glibc, GLib, GStreamer, libdrm, ...) stays Debian's, so that one copy of it is
# loaded per process. Repeats until every library under <bianbu> resolves.
set -eu
B=$1
DEPS=$2
export LD_LIBRARY_PATH="$B/lib"
for _ in 1 2 3 4 5 6; do
  missing=$(for f in "$B"/gst/*.so "$B"/dri/*.so "$B"/lib/*.so* /usr/lib/libv4l2_linlonv5v7_codec.so; do
              ldd "$f" 2>/dev/null; done | awk '/not found/ {print $1}' | sort -u)
  [ -z "$missing" ] && break
  for m in $missing; do
    if [ -e "$DEPS/$m" ]; then cp -L "$DEPS/$m" "$B/lib/"; else echo "pick-deps: $m is in neither image" >&2; fi
  done
done
# MPP's own libraries, which it may dlopen rather than link
for l in "$DEPS"/libspacemit_mpp*.so* "$DEPS"/lib*_codec.so; do
  [ -e "$l" ] && [ ! -e "$B/lib/$(basename "$l")" ] && cp -L "$l" "$B/lib/"
done
for f in "$B"/gst/*.so "$B"/dri/*.so "$B"/lib/*.so*; do
  ldd "$f" 2>/dev/null | grep 'not found' | sed "s|^|$f: |" || true
done
# shellcheck disable=SC2012 # a count for the build's log, of library names without newlines
echo "pick-deps: $(ls "$B/lib" | wc -l) libraries in $B/lib"

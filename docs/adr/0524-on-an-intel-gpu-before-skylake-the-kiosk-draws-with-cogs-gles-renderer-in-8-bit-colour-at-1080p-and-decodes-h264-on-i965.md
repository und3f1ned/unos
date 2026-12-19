---
status: accepted
date: 2026-12-19
area: device
decided-by: agent
---

# ADR-0524: On an Intel GPU before Skylake, the kiosk draws with Cog's GLES renderer in 8-bit colour at 1080p and decodes H.264 on i965

## Context

On 2026-12-19 the owner asked for the HDMI kiosk on a PC with a Celeron N3160 (Braswell, its HD 400 a
Gen8 GPU, PCI ID 8086:22b1) and a 4K display. `tv/Dockerfile.x86` was made for the kitchen PC's
Jasper Lake (ADR-0513), and on the N3160 the screen stayed black. Three causes were found there:

- Cog's modeset renderer hands the display the buffers that WebKit draws into, which Mesa makes
  Y-tiled. A display before Skylake (Gen9) scans out linear and X-tiled buffers only, so Cog logged
  `failed to create framebuffer: Invalid argument` and the plane kept the console's blank buffer.
- Cog's GLES renderer drew the menu, but in a 10-bit buffer (XR30): Mesa's first EGL config is a
  10-bit one. i915 logged `CPU pipe C FIFO underrun`, and the display stayed black, at 4K30 and at
  1080p60, and so did the console and a test pattern of modetest afterwards, until a reboot.
- Intel's media driver (iHD) does not know a Braswell GPU (`iHD_drv_video.so init failed`), so every
  video was decoded in software. Its i965 driver decodes H.264, HEVC, VP8 and MPEG-2 there, not VP9
  or AV1.

## Decision

- `tv/k1-tv.sh`, the container's loop, looks at the PCI IDs of the host's GPUs in sysfs. For an
  Intel GPU of Gen6 to Gen8 (Sandy Bridge to Braswell: device IDs `0x01??`, `0x04??`, `0x0a[0-2]?`,
  `0x0c??`, `0x0d??`, `0x0f??`, `0x16??`, `0x22b?`; Broxton's `0x0a84` is a Gen9), it sets:
  - `COG_PLATFORM_PARAMS=renderer=gles`: Cog's GLES renderer, which draws into buffers of its own
    that the display can scan out (X-tiled on the N3160);
  - `allow_rgb10_configs=false`, Mesa's option, so that those buffers are 8-bit (XR24);
  - `COG_PLATFORM_DRM_MODE_MAX=1920x1080@60`: the display's mode up to 1080p60, as on a Raspberry Pi
    (ADR-0521). This departs from ADR-0510, where the owner chose 4K for the boards: such a GPU's
    HDMI goes up to 4K30 only, YouTube serves H.264 up to 1080p, and the GPU would draw the page at
    four times the pixels. Asked on 2026-12-19, the owner chose "1080p60" over 4K30 (in
    translation);
  - `LIBVA_DRIVER_NAME=i965`, and `avdec_vp9` and `vp9dec` at rank none after the image's ranks, so
    that WebKit reports no VP9 and YouTube serves H.264, which i965 decodes.
- `tv/Dockerfile.x86` installs `i965-va-driver` beside `intel-media-va-driver`. A GPU of Gen9 or
  later, such as the kitchen PC's, keeps everything as before: the modeset renderer, its display's
  own mode, iHD and VP9.
- `tv/Dockerfile.x86` also applies `cog-drm-pi-cursor.patch` (ADR-0521): Cog takes the cursor plane
  of the display's CRTC. A Braswell's HDMI port D is on pipe C, and stock Cog put the air mouse's
  cursor on the first cursor plane, pipe A's, where it never showed. On a display on pipe A, the
  kitchen PC's, the patch picks the same plane as before.
- The choice is the image's, made at each start of the container, not the host script's: the host
  pieces do not change (ADR-0520's update installs none), and the PC's branch of
  `tv/k1-tv-host.sh` already passes every node of the GPU.
- `supervisor/tests/test_tv_kiosk.py` runs the choice against a fake sysfs for GPUs of each kind,
  checks that it comes before Cog starts, and checks the recipe's two drivers and patches. Its ledger entry is `device.kiosk-old-intel`.

## Consequences

- On the N3160 the menu shows at 1080p60 and YouTube plays H.264 at 1080p, decoded by the GPU's
  video engine. i915 still logs one FIFO underrun at the kiosk's modeset, with no effect on the
  picture.
- A Gen8 GPU on a 4K display gets 1080p, upscaled by the display. A 4K video on YouTube is not
  offered there.
- A Gen5 or older Intel GPU (Ironlake and before) is not in the list: it is not checked, and it
  takes the defaults, which would not show.
- The list is by PCI ID: a new ID of an old generation would not be in it, but Intel makes no new
  GPUs of those generations.
- The choice of Gen8 was seen on the N3160 alone; the other generations of the list are chosen by
  what i915 and Intel's drivers say of them, not by a check on their display.

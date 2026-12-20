#!/usr/bin/env python3
"""Write an EDID of an HDMI sink that takes stereo sound, for a display or cable that gives none.

vc4 drives a display without an EDID as DVI, with no sound and 1024x768 at most (ADR-0521). The
kernel loads this EDID at boot from the parameter drm.edid_firmware, as on the owner's Pi 400:

    python3 make-edid.py 1920x1080 > /usr/lib/firmware/edid/unos-kiosk.bin
    drm.edid_firmware=HDMI-A-1:edid/unos-kiosk.bin,HDMI-A-2:edid/unos-kiosk.bin   (/boot/firmware/cmdline.txt)

then `sync` before the reboot: an unsynced edit of the FAT partition is lost or cut short.
The mode is 1920x1080 (60 Hz, with 1280x720 and 1024x768 too) or 1024x768 (60 Hz).
"""
import sys

# Detailed timing descriptors: the pixel clock in 10 kHz, the active and blanking sizes, the porches
# and syncs (CEA-861 and VESA DMT), a 800x450 mm picture.
DTD = {
    "1920x1080": bytes([0x02, 0x3A, 0x80, 0x18, 0x71, 0x38, 0x2D, 0x40, 0x58, 0x2C, 0x45, 0x00,
                        0x20, 0xC2, 0x31, 0x00, 0x00, 0x1E]),
    "1024x768": bytes([0x64, 0x19, 0x00, 0x40, 0x41, 0x00, 0x26, 0x30, 0x18, 0x88, 0x36, 0x00,
                       0x20, 0xC2, 0x31, 0x00, 0x00, 0x18]),
}
# CEA-861 video data blocks: 1080p60 (native), 720p60, 480p, 1080p50, 720p50; or 640x480 alone.
VIDEO = {"1920x1080": bytes([0x46, 0x90, 0x04, 0x03, 0x02, 0x1F, 0x13]), "1024x768": bytes([0x41, 0x01])}
AUDIO = bytes([0x23, 0x09, 0x07, 0x07])            # LPCM, 2 channels, 32/44.1/48 kHz, 16/20/24 bit
SPEAKERS = bytes([0x83, 0x01, 0x00, 0x00])         # front left and right
HDMI = bytes([0x65, 0x03, 0x0C, 0x00, 0x10, 0x00])  # HDMI's vendor block, physical address 1.0.0.0
# 1080p's block repeats its native timing; 720p (CEA-861 VIC 4) in the second block.
CEA_DTD = {"1920x1080": bytes([0x01, 0x1D, 0x00, 0x72, 0x51, 0xD0, 0x1E, 0x20, 0x6E, 0x28, 0x55, 0x00,
                               0x20, 0xC2, 0x31, 0x00, 0x00, 0x1E]),
           "1024x768": b""}


def _checksum(block):
    block[127] = -sum(block[:127]) & 0xFF
    return block


def edid(mode):
    base = bytearray(128)
    base[0:8] = bytes([0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00])
    base[8:10] = bytes([0x2E, 0x96])               # the manufacturer "KTV"
    base[10] = 1                                   # product 1
    base[16], base[17] = 1, 2026 - 1990            # made in week 1 of 2026
    base[18], base[19] = 1, 3                      # EDID 1.3
    base[20] = 0x80                                # digital input
    base[21], base[22] = 80, 45                    # 80x45 cm
    base[23] = 120                                 # gamma 2.2
    base[24] = 0x0A                                # RGB colour, the first timing is the native one
    base[25:35] = bytes([0xEE, 0x91, 0xA3, 0x54, 0x4C, 0x99, 0x26, 0x0F, 0x50, 0x54])  # sRGB's
    base[35:38] = bytes([0x21, 0x08, 0x00])        # 640x480, 800x600, 1024x768 at 60 Hz
    standard = [0x81, 0xC0, 0xD1, 0xC0] if mode == "1920x1080" else []  # 1280x720, 1920x1080 at 60 Hz
    base[38:54] = bytes(standard + [0x01, 0x01] * ((16 - len(standard)) // 2))
    base[54:72] = DTD[mode]
    # The range limits: 50-75 Hz, 15-80 kHz, a pixel clock up to 150 MHz (GTF) or 80 MHz.
    clock = [15, 0x01] if mode == "1920x1080" else [8, 0x00]
    base[72:90] = bytes([0, 0, 0, 0xFD, 0, 50, 75, 15, 80, *clock, 0x0A] + [0x20] * 6)
    base[90:108] = bytes([0, 0, 0, 0xFC, 0]) + b"UNOS-KIOSK\n" + b" " * 2
    base[108:126] = bytes([0, 0, 0, 0x10, 0] + [0] * 13)
    base[126] = 1                                  # one extension: CEA-861
    blocks = VIDEO[mode] + AUDIO + SPEAKERS + HDMI
    cea = bytearray(128)
    cea[0:4] = bytes([0x02, 0x03, 4 + len(blocks), 0x40])  # CEA-861 rev 3, basic audio
    cea[4:4 + len(blocks)] = blocks
    cea[4 + len(blocks):4 + len(blocks) + len(CEA_DTD[mode])] = CEA_DTD[mode]
    return bytes(_checksum(base) + _checksum(cea))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in DTD:
        sys.exit(f"usage: {sys.argv[0]} {'|'.join(DTD)}")
    sys.stdout.buffer.write(edid(sys.argv[1]))

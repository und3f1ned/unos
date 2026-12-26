/* Test only, never deployed: asks Cog's GLES renderer for frames out of turn, as WPEBackend-fdo does when the
 * surface of another page goes, and refuses page flips (cog-drm-gles-flips.patch, ADR-0533).
 *   gcc -shared -fPIC -O2 -o early-frame.so early-frame.c -ldl
 *   LD_PRELOAD=early-frame.so EARLY_MS=500 cog --platform=drm ...   an extra frame every 500 ms
 *   LD_PRELOAD=early-frame.so FLIP_FAIL=300 cog --platform=drm ...  every 300th page flip refused, as busy
 *   FLIP_FAIL=1: every page flip refused; the picture then changes about once a second and never goes
 *   MODE_FAIL=3, with FLIP_FAIL: after each refused flip, setting the mode fails twice as well
 * Without the patch, EARLY_MS=500 turned the display of a Raspberry Pi 400 black within seconds of a video's
 * start, with the sound playing on. It prints each failed flip, and each removal of the frame buffer
 * shown last, which turns the display off. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

extern unsigned g_timeout_add (unsigned ms, int (*f) (void *), void *data);

static void *exportable;
static uint32_t shown;

/* Cog opens its platform module with dlopen, so the module's libraries are not in the global scope. */
static void *
real (const char *name)
{
    static const char *libs[] = { "libdrm.so.2", "libWPEBackend-fdo-1.0.so.1" };
    void *f = dlsym (RTLD_NEXT, name);

    for (int i = 0; !f && i < 2; i++) {
        void *lib = dlopen (libs[i], RTLD_NOW | RTLD_NOLOAD);
        if (lib)
            f = dlsym (lib, name);
    }
    if (!f)
        abort ();
    return f;
}

static int
setting (const char *name)
{
    const char *value = getenv (name);
    return value ? atoi (value) : 0;
}

static int
early (void *data)
{
    ((void (*) (void *)) real ("wpe_view_backend_exportable_fdo_dispatch_frame_complete")) (exportable);
    return 1;
}

void
wpe_view_backend_exportable_fdo_dispatch_frame_complete (void *e)
{
    if (!exportable && setting ("EARLY_MS"))
        g_timeout_add (setting ("EARLY_MS"), early, NULL);
    exportable = e;
    ((void (*) (void *)) real ("wpe_view_backend_exportable_fdo_dispatch_frame_complete")) (e);
}

int
drmModePageFlip (int fd, uint32_t crtc, uint32_t fb, uint32_t flags, void *data)
{
    static int count;
    int every = setting ("FLIP_FAIL"), ret;

    if (every && ++count % every == 0) {
        errno = EBUSY;
        ret = -EBUSY;
    } else {
        ret = ((int (*) (int, uint32_t, uint32_t, uint32_t, void *)) real ("drmModePageFlip")) (fd, crtc, fb, flags, data);
    }
    if (ret)
        fprintf (stderr, "early-frame: the flip to %u failed: %s\n", fb, strerror (-ret));
    else
        shown = fb;
    return ret;
}

int
drmModeSetCrtc (int fd, uint32_t crtc, uint32_t fb, uint32_t x, uint32_t y, uint32_t *connectors, int count, void *mode)
{
    static int calls;
    int every = setting ("MODE_FAIL");

    if (every && calls++ % every) {
        fprintf (stderr, "early-frame: setting the mode with %u refused\n", fb);
        errno = EBUSY;
        return -EBUSY;
    }
    int ret = ((int (*) (int, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t *, int, void *)) real ("drmModeSetCrtc")) (
        fd, crtc, fb, x, y, connectors, count, mode);
    if (!ret)
        shown = fb;
    return ret;
}

int
drmModeRmFB (int fd, uint32_t fb)
{
    if (fb == shown)
        fprintf (stderr, "early-frame: the frame buffer shown last, %u, is removed\n", fb);
    return ((int (*) (int, uint32_t)) real ("drmModeRmFB")) (fd, fb);
}

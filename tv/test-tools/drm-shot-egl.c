/* Test only: drm-shot-egl OUT.ppm [SCALE] writes what the display shows (the largest plane in use,
 * the primary) as a PPM scaled down by SCALE (default 2), read through the GPU: EGL imports the
 * framebuffer with its modifier, so that any tiling or compression (i915's Y-tiled CCS) reads right.
 * Needs CAP_SYS_ADMIN (GETFB2's handles). Built into unos-kiosk-shot (Dockerfile.shot-x86). */
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES2/gl2.h>
#include <GLES2/gl2ext.h>
#include <fcntl.h>
#include <gbm.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <xf86drm.h>
#include <xf86drmMode.h>

static int die(const char *m) { fprintf(stderr, "drm-shot-egl: %s\n", m); return 1; }

int main(int argc, char **argv)
{
    const char *card = getenv("CARD") ? getenv("CARD") : "/dev/dri/card1";
    int scale = argc > 2 ? atoi(argv[2]) : 2;
    if (argc < 2 || scale < 1) return die("usage: drm-shot-egl OUT.ppm [SCALE]");
    int fd = open(card, O_RDWR | O_CLOEXEC);
    if (fd < 0) return die("cannot open the card");
    drmSetClientCap(fd, DRM_CLIENT_CAP_UNIVERSAL_PLANES, 1);
    drmModePlaneRes *pr = drmModeGetPlaneResources(fd);
    drmModeFB2 *fb = NULL;
    for (unsigned i = 0; pr && i < pr->count_planes; i++) {
        drmModePlane *p = drmModeGetPlane(fd, pr->planes[i]);
        if (p && p->fb_id) {
            drmModeFB2 *f = drmModeGetFB2(fd, p->fb_id);
            if (f && (!fb || f->width * f->height > fb->width * fb->height)) fb = f;
        }
    }
    if (!fb || !fb->handles[0]) return die("no framebuffer on screen (or no CAP_SYS_ADMIN)");
    EGLint a[64], n = 0;
    a[n++] = EGL_WIDTH; a[n++] = fb->width; a[n++] = EGL_HEIGHT; a[n++] = fb->height;
    a[n++] = EGL_LINUX_DRM_FOURCC_EXT; a[n++] = fb->pixel_format;
    static const EGLint FD[] = {EGL_DMA_BUF_PLANE0_FD_EXT, EGL_DMA_BUF_PLANE1_FD_EXT, EGL_DMA_BUF_PLANE2_FD_EXT, EGL_DMA_BUF_PLANE3_FD_EXT};
    static const EGLint OFF[] = {EGL_DMA_BUF_PLANE0_OFFSET_EXT, EGL_DMA_BUF_PLANE1_OFFSET_EXT, EGL_DMA_BUF_PLANE2_OFFSET_EXT, EGL_DMA_BUF_PLANE3_OFFSET_EXT};
    static const EGLint PITCH[] = {EGL_DMA_BUF_PLANE0_PITCH_EXT, EGL_DMA_BUF_PLANE1_PITCH_EXT, EGL_DMA_BUF_PLANE2_PITCH_EXT, EGL_DMA_BUF_PLANE3_PITCH_EXT};
    static const EGLint LO[] = {EGL_DMA_BUF_PLANE0_MODIFIER_LO_EXT, EGL_DMA_BUF_PLANE1_MODIFIER_LO_EXT, EGL_DMA_BUF_PLANE2_MODIFIER_LO_EXT, EGL_DMA_BUF_PLANE3_MODIFIER_LO_EXT};
    static const EGLint HI[] = {EGL_DMA_BUF_PLANE0_MODIFIER_HI_EXT, EGL_DMA_BUF_PLANE1_MODIFIER_HI_EXT, EGL_DMA_BUF_PLANE2_MODIFIER_HI_EXT, EGL_DMA_BUF_PLANE3_MODIFIER_HI_EXT};
    for (int i = 0; i < 4 && fb->handles[i]; i++) {
        int dfd;
        if (drmPrimeHandleToFD(fd, fb->handles[i], DRM_CLOEXEC, &dfd)) return die("cannot export the framebuffer");
        a[n++] = FD[i]; a[n++] = dfd; a[n++] = OFF[i]; a[n++] = fb->offsets[i]; a[n++] = PITCH[i]; a[n++] = fb->pitches[i];
        if (fb->flags & DRM_MODE_FB_MODIFIERS) {
            a[n++] = LO[i]; a[n++] = (EGLint) (fb->modifier & 0xffffffff); a[n++] = HI[i]; a[n++] = (EGLint) (fb->modifier >> 32);
        }
    }
    a[n++] = EGL_NONE;
    struct gbm_device *gbm = gbm_create_device(fd);
    PFNEGLGETPLATFORMDISPLAYEXTPROC get_display = (void *) eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay dpy = get_display(EGL_PLATFORM_GBM_KHR, gbm, NULL);
    if (!eglInitialize(dpy, NULL, NULL)) return die("no EGL");
    eglBindAPI(EGL_OPENGL_ES_API);
    static const EGLint ctx_attr[] = {EGL_CONTEXT_CLIENT_VERSION, 2, EGL_NONE};
    EGLContext ctx = eglCreateContext(dpy, EGL_NO_CONFIG_KHR, EGL_NO_CONTEXT, ctx_attr);
    if (ctx == EGL_NO_CONTEXT || !eglMakeCurrent(dpy, EGL_NO_SURFACE, EGL_NO_SURFACE, ctx)) return die("no GLES context");
    PFNEGLCREATEIMAGEKHRPROC create_image = (void *) eglGetProcAddress("eglCreateImageKHR");
    PFNGLEGLIMAGETARGETTEXTURE2DOESPROC target = (void *) eglGetProcAddress("glEGLImageTargetTexture2DOES");
    EGLImageKHR img = create_image(dpy, EGL_NO_CONTEXT, EGL_LINUX_DMA_BUF_EXT, NULL, a);
    if (img == EGL_NO_IMAGE_KHR) return die("cannot import the framebuffer");
    GLuint tex, fbo;
    glGenTextures(1, &tex);
    glBindTexture(GL_TEXTURE_2D, tex);
    target(GL_TEXTURE_2D, img);
    glGenFramebuffers(1, &fbo);
    glBindFramebuffer(GL_FRAMEBUFFER, fbo);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0);
    if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) return die("cannot read the framebuffer");
    unsigned w = fb->width, h = fb->height;
    unsigned char *px = malloc((size_t) w * h * 4);
    glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, px);
    FILE *out = fopen(argv[1], "wb");
    if (!out) return die("cannot write the output");
    fprintf(out, "P6\n%u %u\n255\n", w / scale, h / scale);
    for (unsigned y = 0; y < h / scale; y++)
        for (unsigned x = 0; x < w / scale; x++) {
            unsigned char *p = px + ((size_t) (y * scale) * w + x * scale) * 4;
            fputc(p[0], out); fputc(p[1], out); fputc(p[2], out);
        }
    fclose(out);
    printf("%ux%u %08x modifier %#llx -> %s\n", w, h, fb->pixel_format, (unsigned long long) fb->modifier, argv[1]);
    return 0;
}

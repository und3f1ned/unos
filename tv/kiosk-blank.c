/* unos-kiosk: the display off while the screen is off (the remote's Power, kiosk-keys.py): unos-kiosk.sh runs
 * this instead of Cog. As the DRM master it turns every CRTC off, so that HDMI carries no signal and
 * the TV can go to standby, and holds the device until it is ended (SIGTERM, any key); then Cog
 * takes the display again. */
#include <errno.h>
#include <fcntl.h>
#include <glob.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <xf86drm.h>
#include <xf86drmMode.h>

int
main (void)
{
    glob_t cards;
    sigset_t stop;
    int display = -1, sig;

    sigemptyset (&stop);
    sigaddset (&stop, SIGTERM);
    sigaddset (&stop, SIGINT);
    sigprocmask (SIG_BLOCK, &stop, NULL);

    if (glob ("/dev/dri/card*", 0, NULL, &cards) == 0) {
        for (size_t i = 0; i < cards.gl_pathc && display < 0; i++) {
            int fd = open (cards.gl_pathv[i], O_RDWR | O_CLOEXEC);
            drmModeRes *res = fd < 0 ? NULL : drmModeGetResources (fd);

            if (res && res->count_connectors > 0) {
                for (int c = 0; c < res->count_crtcs; c++) {
                    int r = drmModeSetCrtc (fd, res->crtcs[c], 0, 0, 0, NULL, 0, NULL);
                    if (r)
                        fprintf (stderr, "kiosk-blank: %s, CRTC %u: %s\n", cards.gl_pathv[i], res->crtcs[c], strerror (-r));
                }
                fprintf (stderr, "kiosk-blank: %s off\n", cards.gl_pathv[i]);
                display = fd;
            } else if (fd >= 0) {
                close (fd);
            }
            drmModeFreeResources (res);
        }
        globfree (&cards);
    }
    if (display < 0)
        fprintf (stderr, "kiosk-blank: no display found\n");
    sigwait (&stop, &sig);
    return 0;
}

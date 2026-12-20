/* unos-kiosk: a WPE web process extension (cog --web-extensions-dir) that runs unos-kiosk's scripts in the
 * pages, in their own script world and before their own scripts:
 *  - kiosk-page.js in every page's main frame: window.kioskOsd(json) shows a message on the screen.
 *    The messages of kiosk-keys.py (the sound's level) come through /tmp/unos-kiosk/osd: when the file
 *    changes, it goes to kioskOsd in every page of this process;
 *  - yt-noads.js (no ads, SponsorBlock) in every frame of YouTube's pages, so that its JSON.parse
 *    is the one the page gets, and yt-keys.js (the remote's keys) in their main frame;
 *  - yt-seek.js, a seek to a keyframe, in YouTube's main frame when UNOS_KIOSK_KEYFRAME_SEEK is 1, as
 *    on a Raspberry Pi (Dockerfile.bcm2711, ADR-0522). */
#include <wpe/webkit-web-process-extension.h>

#ifndef SCRIPT_DIR
#define SCRIPT_DIR "/usr/local/share/unos-kiosk/"
#endif
#define OSD_DIR "/tmp/unos-kiosk"
#define OSD_NAME "osd"

static char *page_js, *noads_js, *keys_js, *seek_js;
static GPtrArray *pages;  /* WebKitWebPage, weak */
static GFileMonitor *osd_monitor;

static char *
load (const char *name)
{
    GError *error = NULL;
    char *path = g_build_filename (SCRIPT_DIR, name, NULL), *text = NULL;

    if (!g_file_get_contents (path, &text, NULL, &error)) {
        g_printerr ("kioskext: %s\n", error->message);
        g_error_free (error);
    }
    g_free (path);
    return text;
}

static gboolean
is_youtube (const char *uri)
{
    GUri *u;
    gboolean yes = FALSE;

    if (!uri || !(u = g_uri_parse (uri, G_URI_FLAGS_NONE, NULL)))
        return FALSE;
    if (g_uri_get_host (u)) {
        const char *host = g_uri_get_host (u);
        yes = g_str_equal (host, "youtube.com") || g_str_has_suffix (host, ".youtube.com");
    }
    g_uri_unref (u);
    return yes;
}

static void
run (JSCContext *ctx, const char *script, const char *name, const char *uri)
{
    JSCValue *result;
    JSCException *exception;

    if (!script)
        return;
    result = jsc_context_evaluate_with_source_uri (ctx, script, -1, name, 1);
    exception = jsc_context_get_exception (ctx);
    if (exception) {
        g_printerr ("kioskext: %s\n", jsc_exception_report (exception));
        jsc_context_clear_exception (ctx);
    } else {
        g_printerr ("kioskext: %s in %s\n", name, uri);
    }
    g_clear_object (&result);
}

static void
window_object_cleared (WebKitScriptWorld *world, WebKitWebPage *page, WebKitFrame *frame, gpointer data)
{
    const char *uri = webkit_frame_get_uri (frame);
    gboolean main = webkit_frame_is_main_frame (frame), youtube = is_youtube (uri);
    JSCContext *ctx;

    if (!main && !youtube)
        return;
    ctx = webkit_frame_get_js_context_for_script_world (frame, world);
    if (main)
        run (ctx, page_js, "unos-kiosk:kiosk-page.js", uri);
    if (youtube)
        run (ctx, noads_js, "unos-kiosk:yt-noads.js", uri);
    if (youtube && main) {
        run (ctx, keys_js, "unos-kiosk:yt-keys.js", uri);
        run (ctx, seek_js, "unos-kiosk:yt-seek.js", uri);
    }
    g_object_unref (ctx);
}

static void
show (WebKitWebPage *page, const char *message)
{
    /* deprecated in 2.48, with nothing in its place for an extension */
    G_GNUC_BEGIN_IGNORE_DEPRECATIONS
    WebKitFrame *frame = webkit_web_page_get_main_frame (page);
    G_GNUC_END_IGNORE_DEPRECATIONS
    JSCContext *ctx = webkit_frame_get_js_context_for_script_world (frame, webkit_script_world_get_default ());
    JSCValue *fn = jsc_context_get_value (ctx, "kioskOsd");

    if (jsc_value_is_function (fn)) {
        JSCValue *result = jsc_value_function_call (fn, G_TYPE_STRING, message, G_TYPE_NONE);
        g_clear_object (&result);
        jsc_context_clear_exception (ctx);
    }
    g_object_unref (fn);
    g_object_unref (ctx);
}

static gboolean
is_osd_file (GFile *file)
{
    char *name = file ? g_file_get_basename (file) : NULL;
    gboolean yes = g_strcmp0 (name, OSD_NAME) == 0;

    g_free (name);
    return yes;
}

/* kiosk-keys.py writes the file anew and renames it into place. */
static void
osd_changed (GFileMonitor *monitor, GFile *file, GFile *other, GFileMonitorEvent event, gpointer data)
{
    char *message;

    if (event == G_FILE_MONITOR_EVENT_DELETED || event == G_FILE_MONITOR_EVENT_MOVED_OUT ||
        !(is_osd_file (file) || is_osd_file (other)))
        return;
    if (!g_file_get_contents (OSD_DIR "/" OSD_NAME, &message, NULL, NULL))
        return;
    for (guint i = 0; i < pages->len; i++)
        show (g_ptr_array_index (pages, i), message);
    g_free (message);
}

static void
page_gone (gpointer data, GObject *page)
{
    g_ptr_array_remove (pages, page);
}

static void
page_created (WebKitWebProcessExtension *extension, WebKitWebPage *page, gpointer data)
{
    g_ptr_array_add (pages, page);
    g_object_weak_ref (G_OBJECT (page), page_gone, NULL);
}

G_MODULE_EXPORT void
webkit_web_process_extension_initialize (WebKitWebProcessExtension *extension)
{
    GFile *dir = g_file_new_for_path (OSD_DIR);

    page_js = load ("kiosk-page.js");
    noads_js = load ("yt-noads.js");
    keys_js = load ("yt-keys.js");
    if (g_strcmp0 (g_getenv ("UNOS_KIOSK_KEYFRAME_SEEK"), "1") == 0)
        seek_js = load ("yt-seek.js");
    pages = g_ptr_array_new ();
    g_signal_connect (extension, "page-created", G_CALLBACK (page_created), NULL);
    g_signal_connect (webkit_script_world_get_default (), "window-object-cleared",
                      G_CALLBACK (window_object_cleared), NULL);
    osd_monitor = g_file_monitor_directory (dir, G_FILE_MONITOR_WATCH_MOVES, NULL, NULL);
    if (osd_monitor)
        g_signal_connect (osd_monitor, "changed", G_CALLBACK (osd_changed), NULL);
    else
        g_printerr ("kioskext: cannot follow " OSD_DIR "/" OSD_NAME "\n");
    g_object_unref (dir);
}

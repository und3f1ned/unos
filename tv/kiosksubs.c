/* kiosksubs: a GStreamer tracer that keeps the subtitles inside a video file away from WebKit.
 *
 * WebKit (2.48.3, Debian's, and its main branch on 2026-12-16) joins the subtitle streams of a <video> in
 * a concat element (TextCombinerGStreamer.cpp), which passes the first stream alone and holds
 * the others until it ends. playbin's playsink waits for data on its subtitle pad before it
 * links its sinks, and the first stream's data waits in decodebin's queue for the pictures and
 * the sound, which wait in playsink: when the file's first subtitle stream has its first line
 * late and a later one has its first line early, the video never starts (readyState 0). That is
 * Matroska films with many audio and subtitle tracks.
 *
 * So uridecodebin's caps leave out raw text and subpictures: decodebin exposes no such stream (it
 * posts a warning that it has no decoder for it) and WebKit has nothing to join. The price: the
 * remote's menu key no longer turns on a subtitle of the file itself, only the .srt beside it,
 * which WebKit reads through a <track>.
 * playbin3 (YouTube's MSE) uses uridecodebin3, which this does not touch.
 *
 * Loaded by GST_TRACERS=kiosksubs (unos-kiosk.sh), from GST_PLUGIN_PATH (ADR-0531). */
#include <gst/gst.h>

typedef struct {
    GstTracer parent;
} KioskSubs;

typedef struct {
    GstTracerClass parent_class;
} KioskSubsClass;

G_DEFINE_TYPE (KioskSubs, kiosk_subs, GST_TYPE_TRACER)

static void
element_new (GObject *self, GstClockTime ts, GstElement *element)
{
    GstElementFactory *factory = gst_element_get_factory (element);
    GstCaps *caps;

    if (!factory || g_strcmp0 (GST_OBJECT_NAME (factory), "uridecodebin") != 0)
        return;
    caps = gst_caps_from_string ("video/x-raw(ANY); audio/x-raw(ANY)");
    g_object_set (element, "caps", caps, NULL);
    gst_caps_unref (caps);
}

static void
kiosk_subs_init (KioskSubs *self)
{
    gst_tracing_register_hook (GST_TRACER (self), "element-new", G_CALLBACK (element_new));
}

static void
kiosk_subs_class_init (KioskSubsClass *klass)
{
}

static gboolean
plugin_init (GstPlugin *plugin)
{
    return gst_tracer_register (plugin, "kiosksubs", kiosk_subs_get_type ());
}

#define PACKAGE "unos-kiosk"
GST_PLUGIN_DEFINE (GST_VERSION_MAJOR, GST_VERSION_MINOR, kiosksubs,
    "unos-kiosk: no subtitle stream of a file for WebKit", plugin_init, "1.0", "LGPL", "unos-kiosk", "unos-kiosk")

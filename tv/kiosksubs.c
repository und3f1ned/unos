/* kiosksubs: a GStreamer tracer for WebKit's two faults with a film: it keeps the subtitles inside a
 * video file away from WebKit, and the ups and downs of playbin's small buffer.
 *
 * The subtitles (ADR-0531). WebKit (2.48.3, Debian's, and its main branch on 2026-12-16) joins the subtitle streams of a <video> in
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
 * The buffer (ADR-0534). uridecodebin reports how full its queue2 is, 2 MB, and WebKit pauses the film
 * when it is nearly empty and plays it when it is full again: right when the network stops. But after a
 * jump the demuxer empties the queue as fast as it fills, and the film was paused and played tens of times
 * in up to 5 s. And while such a pause is still being made, WebKit takes back that it waits for the buffer
 * (MediaPlayerPrivateGStreamer::updateStates, GST_STATE_CHANGE_ASYNC): the full buffer then starts nothing,
 * and the film stands until a key is pressed. So:
 * - from a jump on, the queue does not report that it is empty until it has been full once (a queue that was
 *   low when its reports go off says 100 % once). Full is 2 MB: by its rate estimate it would also stop at
 *   2 s of the film, which never comes to 80 % of that in a film below 6.7 Mbit/s;
 * - when a preroll is done (ASYNC_DONE), playbin tells the level again, 100 % after a jump: WebKit marks
 *   itself as waiting for each jump, until it hears of a full buffer. If the level was low since the last
 *   preroll, it tells 0 % first, so that WebKit knows again that it waits.
 *
 * Loaded by GST_TRACERS=kiosksubs (unos-kiosk.sh), from GST_PLUGIN_PATH. */
#include <gst/gst.h>

typedef struct {
    GstTracer parent;
} KioskSubs;

typedef struct {
    GstTracerClass parent_class;
} KioskSubsClass;

G_DEFINE_TYPE (KioskSubs, kiosk_subs, GST_TYPE_TRACER)

static gboolean
made_by (GstElement *element, const char *name)
{
    GstElementFactory *factory = gst_element_get_factory (element);

    return factory && g_strcmp0 (GST_OBJECT_NAME (factory), name) == 0;
}

/* What a playbin's last message of its buffer said, and whether one said "low" since its last preroll. */
typedef struct {
    gint level, fell;
} Told;

/* WebKit's own limits for playbin: it waits below LOW and goes on from FULL (updateBufferingStatus). */
#define LOW 20
#define FULL 80

static GQuark
told_quark (void)
{
    return g_quark_from_static_string ("kiosksubs-told");
}

static void
element_new (GObject *self, GstClockTime ts, GstElement *element)
{
    GstCaps *caps;
    Told *told;

    if (made_by (element, "playbin")) {
        told = g_new0 (Told, 1);
        told->level = 100;
        g_object_set_qdata_full (G_OBJECT (element), told_quark (), told, g_free);
    }
    if (!made_by (element, "uridecodebin"))
        return;
    caps = gst_caps_from_string ("video/x-raw(ANY); audio/x-raw(ANY)");
    g_object_set (element, "caps", caps, NULL);
    gst_caps_unref (caps);
}

/* What comes into the queue: a jump's flush, or data. */
static GstPadProbeReturn
queue_fed (GstPad *pad, GstPadProbeInfo *info, gpointer queue)
{
    gboolean reports;
    guint bytes, max;

    if (GST_PAD_PROBE_INFO_TYPE (info) & GST_PAD_PROBE_TYPE_EVENT_FLUSH) {
        g_object_set (queue, "use-buffering", FALSE, NULL);
        return GST_PAD_PROBE_OK;
    }
    g_object_get (queue, "use-buffering", &reports, "current-level-bytes", &bytes, "max-size-bytes", &max, NULL);
    if (!reports && bytes >= max / 100 * FULL)
        g_object_set (queue, "use-buffering", TRUE, NULL);
    return GST_PAD_PROBE_OK;
}

/* uridecodebin turns its queue's reports on before it adds the queue. */
static void
bin_add_post (GObject *self, GstClockTime ts, GstBin *bin, GstElement *element, gboolean added)
{
    GstPad *pad;

    if (!added || !made_by (GST_ELEMENT (bin), "uridecodebin") || !made_by (element, "queue2"))
        return;
    g_object_set (element, "use-buffering", FALSE, "use-rate-estimate", FALSE, NULL);
    pad = gst_element_get_static_pad (element, "sink");
    gst_pad_add_probe (pad, GST_PAD_PROBE_TYPE_BUFFER | GST_PAD_PROBE_TYPE_BUFFER_LIST | GST_PAD_PROBE_TYPE_EVENT_FLUSH,
        queue_fed, element, NULL);
    gst_object_unref (pad);
}

static void
tell (GstElement *playbin, gint level)
{
    gst_element_post_message (playbin, gst_message_new_buffering (GST_OBJECT (playbin), level));
}

/* A message of an element, before its bus gets it: playbin's own and those of its parts. */
static void
element_post_message (GObject *self, GstClockTime ts, GstElement *element, GstMessage *message)
{
    Told *told = g_object_get_qdata (G_OBJECT (element), told_quark ());
    gint level;

    if (!told)
        return;
    if (GST_MESSAGE_TYPE (message) == GST_MESSAGE_BUFFERING && GST_MESSAGE_SRC (message) != GST_OBJECT (element)) {
        gst_message_parse_buffering (message, &level);
        g_atomic_int_set (&told->level, level);
        if (level < LOW)
            g_atomic_int_set (&told->fell, TRUE);
    } else if (GST_MESSAGE_TYPE (message) == GST_MESSAGE_ASYNC_DONE) {
        level = g_atomic_int_get (&told->level);
        if (g_atomic_int_compare_and_exchange (&told->fell, TRUE, FALSE))
            tell (element, 0);
        if (level >= FULL)
            tell (element, level);
    }
}

static void
kiosk_subs_init (KioskSubs *self)
{
    gst_tracing_register_hook (GST_TRACER (self), "element-new", G_CALLBACK (element_new));
    gst_tracing_register_hook (GST_TRACER (self), "bin-add-post", G_CALLBACK (bin_add_post));
    gst_tracing_register_hook (GST_TRACER (self), "element-post-message-pre", G_CALLBACK (element_post_message));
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
    "unos-kiosk: no subtitle stream of a file for WebKit, and a sane buffer level", plugin_init, "1.0", "LGPL", "unos-kiosk", "unos-kiosk")

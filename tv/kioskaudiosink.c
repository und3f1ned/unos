/* unos-kiosk: the audio sink of WebKit's media player (it asks autoaudiosink, which takes
 * the sink of the highest rank, this one). It is alsasink with the sound played a
 * set time after its timestamps: the pictures reach the screen later than the sound
 * reaches HDMI, and the delay evens that out. The delay, in milliseconds, is in
 * /data/audio-delay-ms (the host's unos-kiosk/data), read for each new player, so a
 * change applies to the next video; without the file it is UNOS_KIOSK_AUDIO_DELAY_MS, or 100.
 * A negative delay plays the sound earlier. WebKit sets ts-offset on its audio sink
 * too: that is added to the delay.
 * Before alsasink, the remote's volume: /tmp/unos-kiosk/volume ("level muted", the level 0 to
 * MAX_LEVEL, from kiosk-keys.py) is followed as it changes, on a cubic scale: above 100 it
 * amplifies, clipped at full scale, for a film's 5.1 sound, quiet once mixed down to stereo
 * (ADR-0532). It is an audioamplify and not a volume element: playbin takes an element with
 * GstStreamVolume in its audio sink as its own volume, so the page's video.volume, 1 at first,
 * would replace the remote's level. The page's volume is playbin's own, before this sink, and
 * the two multiply (ADR-0518). */
#include <gio/gio.h>
#include <gst/audio/gstaudiosink.h>
#include <gst/gst.h>
#include <stdio.h>

#define DELAY_FILE "/data/audio-delay-ms"
#define DEFAULT_DELAY_MS 100
#define VOLUME_DIR "/tmp/unos-kiosk"
#define VOLUME_NAME "volume"
#define MAX_LEVEL 150

typedef struct {
    GstBin parent;
    GstElement *sink, *gain;
    GFileMonitor *monitor;
    gint64 delay;           /* ns */
    gint64 ts_offset;       /* ns, WebKit's */
} KioskAudioSink;
typedef struct { GstBinClass parent_class; } KioskAudioSinkClass;

GType kiosk_audio_sink_get_type (void);
G_DEFINE_TYPE (KioskAudioSink, kiosk_audio_sink, GST_TYPE_BIN)

enum { PROP_0, PROP_TS_OFFSET };

static GstStaticPadTemplate sink_template =
    GST_STATIC_PAD_TEMPLATE ("sink", GST_PAD_SINK, GST_PAD_ALWAYS, GST_STATIC_CAPS ("audio/x-raw"));

static gint64
delay_ms (void)
{
    const char *env = g_getenv ("UNOS_KIOSK_AUDIO_DELAY_MS");
    gint64 ms = env ? g_ascii_strtoll (env, NULL, 10) : DEFAULT_DELAY_MS;
    char *text;

    if (g_file_get_contents (DELAY_FILE, &text, NULL, NULL)) {
        ms = g_ascii_strtoll (g_strstrip (text), NULL, 10);
        g_free (text);
    }
    return CLAMP (ms, -1000, 1000);
}

/* Someone else (WebKit, finding alsasink in here) setting the inner sink's offset:
 * the delay goes back on top. */
static void
inner_offset_changed (GObject *sink, GParamSpec *pspec, KioskAudioSink *self)
{
    gint64 now, want = self->ts_offset + self->delay;

    g_object_get (sink, "ts-offset", &now, NULL);
    if (now != want) {
        g_printerr ("kioskaudiosink: alsasink's ts-offset set to %" G_GINT64_FORMAT " ms, taking it as WebKit's\n",
                    now / GST_MSECOND);
        self->ts_offset = now;
        g_object_set (sink, "ts-offset", now + self->delay, NULL);
    }
}

static void
read_volume (KioskAudioSink *self)
{
    char *text;
    int level = 100, muted = 0;
    double v;

    if (g_file_get_contents (VOLUME_DIR "/" VOLUME_NAME, &text, NULL, NULL)) {
        if (sscanf (text, "%d %d", &level, &muted) < 1)
            level = 100;
        g_free (text);
    }
    level = CLAMP (level, 0, MAX_LEVEL);
    v = level / 100.0;
    g_object_set (self->gain, "amplification", muted ? 0.0 : v * v * v, NULL);
    g_printerr ("kioskaudiosink: volume %d%%%s\n", level, muted ? ", muted" : "");
}

static gboolean
is_volume_file (GFile *file)
{
    char *name = file ? g_file_get_basename (file) : NULL;
    gboolean yes = g_strcmp0 (name, VOLUME_NAME) == 0;

    g_free (name);
    return yes;
}

/* kiosk-keys.py writes the file anew and renames it into place. */
static void
volume_changed (GFileMonitor *monitor, GFile *file, GFile *other, GFileMonitorEvent event, KioskAudioSink *self)
{
    if (event != G_FILE_MONITOR_EVENT_DELETED && event != G_FILE_MONITOR_EVENT_MOVED_OUT &&
        (is_volume_file (file) || is_volume_file (other)))
        read_volume (self);
}

/* A pause stops the sound card's stream and drops what it has not played, as alsasink itself does
 * with a card that cannot pause (ADR-0530). A stream paused in the card does not outlive a suspend
 * of the host: the kitchen PC's USB card then takes one buffer and plays none of it, the video waits
 * for its clock, and after the next pause alsasink's thread waits forever for room in that buffer.
 * WebKit's main thread waits for the thread when it closes the player: Back did nothing. */
static void
stop_on_pause (GstElement *alsasink)
{
    GstAudioSinkClass *klass = (GstAudioSinkClass *) G_OBJECT_GET_CLASS (alsasink);

    klass->pause = klass->stop;
    klass->resume = NULL;
}

static void
kiosk_audio_sink_init (KioskAudioSink *self)
{
    GstElement *sink = gst_element_factory_make ("alsasink", NULL);
    GstElement *gain = gst_element_factory_make ("audioamplify", NULL);
    GFile *dir = g_file_new_for_path (VOLUME_DIR);
    GstPad *target, *ghost;
    gint64 ms = delay_ms ();

    if (!sink || !gain) {
        g_printerr ("kioskaudiosink: no alsasink or audioamplify\n");
        if (sink)
            gst_object_unref (gst_object_ref_sink (sink));
        if (gain)
            gst_object_unref (gst_object_ref_sink (gain));
        g_object_unref (dir);
        return;
    }
    stop_on_pause (sink);
    self->sink = sink;
    self->gain = gain;
    self->delay = ms * GST_MSECOND;
    g_object_set (sink, "ts-offset", self->delay, NULL);
    g_signal_connect (sink, "notify::ts-offset", G_CALLBACK (inner_offset_changed), self);
    read_volume (self);
    self->monitor = g_file_monitor_directory (dir, G_FILE_MONITOR_WATCH_MOVES, NULL, NULL);
    g_object_unref (dir);
    if (self->monitor)
        g_signal_connect (self->monitor, "changed", G_CALLBACK (volume_changed), self);
    else
        g_printerr ("kioskaudiosink: cannot follow " VOLUME_DIR "/" VOLUME_NAME "\n");
    gst_bin_add_many (GST_BIN (self), gain, sink, NULL);
    gst_element_link (gain, sink);
    target = gst_element_get_static_pad (gain, "sink");
    ghost = gst_ghost_pad_new_from_template ("sink", target,
        gst_element_class_get_pad_template (GST_ELEMENT_GET_CLASS (self), "sink"));
    gst_object_unref (target);
    gst_element_add_pad (GST_ELEMENT (self), ghost);
    g_printerr ("kioskaudiosink: sound %" G_GINT64_FORMAT " ms after the pictures\n", ms);
}

static void
kiosk_audio_sink_set_property (GObject *object, guint id, const GValue *value, GParamSpec *pspec)
{
    KioskAudioSink *self = (KioskAudioSink *) object;

    if (id != PROP_TS_OFFSET) {
        G_OBJECT_WARN_INVALID_PROPERTY_ID (object, id, pspec);
        return;
    }
    self->ts_offset = g_value_get_int64 (value);
    if (self->sink)
        g_object_set (self->sink, "ts-offset", self->ts_offset + self->delay, NULL);
    g_printerr ("kioskaudiosink: WebKit's ts-offset %" G_GINT64_FORMAT " ms\n", self->ts_offset / GST_MSECOND);
}

static void
kiosk_audio_sink_get_property (GObject *object, guint id, GValue *value, GParamSpec *pspec)
{
    if (id == PROP_TS_OFFSET)
        g_value_set_int64 (value, ((KioskAudioSink *) object)->ts_offset);
    else
        G_OBJECT_WARN_INVALID_PROPERTY_ID (object, id, pspec);
}

static void
kiosk_audio_sink_dispose (GObject *object)
{
    KioskAudioSink *self = (KioskAudioSink *) object;

    if (self->monitor) {
        g_signal_handlers_disconnect_by_data (self->monitor, self);
        g_file_monitor_cancel (self->monitor);
        g_clear_object (&self->monitor);
    }
    G_OBJECT_CLASS (kiosk_audio_sink_parent_class)->dispose (object);
}

static void
kiosk_audio_sink_class_init (KioskAudioSinkClass *klass)
{
    GObjectClass *object_class = G_OBJECT_CLASS (klass);
    GstElementClass *element_class = GST_ELEMENT_CLASS (klass);

    object_class->dispose = kiosk_audio_sink_dispose;
    object_class->set_property = kiosk_audio_sink_set_property;
    object_class->get_property = kiosk_audio_sink_get_property;
    g_object_class_install_property (object_class, PROP_TS_OFFSET,
        g_param_spec_int64 ("ts-offset", "TS offset", "Timestamp offset in nanoseconds, added to the delay",
                            G_MININT64 / 2, G_MAXINT64 / 2, 0, G_PARAM_READWRITE | G_PARAM_STATIC_STRINGS));

    gst_element_class_add_static_pad_template (element_class, &sink_template);
    gst_element_class_set_static_metadata (element_class, "unos-kiosk audio sink", "Sink/Audio",
        "alsasink with the sound delayed to match the pictures, at the remote's volume", "unos-kiosk");
}

static gboolean
plugin_init (GstPlugin *plugin)
{
    return gst_element_register (plugin, "kioskaudiosink", GST_RANK_PRIMARY + 20, kiosk_audio_sink_get_type ());
}

#define PACKAGE "unos-kiosk"
GST_PLUGIN_DEFINE (GST_VERSION_MAJOR, GST_VERSION_MINOR, kioskaudiosink,
    "unos-kiosk audio sink", plugin_init, "1.0", "LGPL", "unos-kiosk", "unos-kiosk")

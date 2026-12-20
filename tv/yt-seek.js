// unos-kiosk: on a Raspberry Pi, a seek in YouTube lands on a keyframe (kioskext.c runs this in YouTube's
// main frame when UNOS_KIOSK_KEYFRAME_SEEK is 1, as Dockerfile.bcm2711 sets it; ADR-0522).
// A seek between two keyframes makes WebKit decode every frame from the keyframe before it, and
// YouTube's fragments are up to about 7 s long: at 1080p50 that is up to 350 frames, which the
// Pi's H.264 decoder needs up to 6 s for. While a seek is pending, YouTube appends the fragment
// under it again every second or two, and WebKit then starts the decode over from the keyframe:
// the seek never ends, and the video stays black, as a video resumed where another device left it
// did. So a seek more than NEAR seconds after a keyframe goes on to the next keyframe when it goes
// forward, back to the one before when it goes back, or back when it is in the last fragment, as
// soon as the sound and the picture there are buffered. The keyframes are the starts of the
// fMP4 fragments of the element's MediaSource's video: each whole moof's tfdt, plus its first
// sample's composition offset (trun), in the track's timescale (the init segment's mdhd), when
// that sample is a sync sample.
(() => {
  if (window.__kioskSeek || !window.MediaSource || !window.SourceBuffer || !window.URL) return;
  Object.defineProperty(window, "__kioskSeek", { value: true });
  const NEAR = 0.5; // a seek this close after a keyframe stays where it is
  const SMALL = 1; // a change of the time this small is the page's own nudge, not a seek
  const NON_SYNC = 0x10000; // sample_is_non_sync_sample, in an fMP4 sample's flags
  const keyframes = new WeakMap(); // a MediaSource -> its video's keyframes' times, sorted
  const timescales = new WeakMap(); // a video SourceBuffer -> its track's timescale
  const sources = new Map(); // a blob: URL -> the MediaSource it was made of, until that closes
  const pending = new Map(); // a media element -> its seek: { from, to }
  const moved = new WeakMap(); // a media element -> the time of the seek this script last moved
  const current = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "currentTime");

  // The keyframes in an appended chunk that starts with a box: the timescale of an init segment,
  // and the time of each whole moof's first sample. A box cut off by the chunk's end is not read.
  const parse = (sb, list, data) => {
    const u8 = data instanceof ArrayBuffer ? new Uint8Array(data)
      : new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
    const type = o => String.fromCharCode(u8[o + 4], u8[o + 5], u8[o + 6], u8[o + 7]);
    const add = f => {
      const scale = timescales.get(sb), flags = f.flags ?? f.defaults;
      if (f.base === null || !scale || (flags !== null && flags & NON_SYNC)) return;
      const time = (f.base + f.offset) / scale + sb.timestampOffset;
      if (!list.some(t => Math.abs(t - time) < 0.001)) {
        list.push(time);
        list.sort((a, b) => a - b);
      }
    };
    let f = null;
    const walk = (start, end) => {
      for (let o = start; o + 8 <= end;) {
        const size = dv.getUint32(o), t = type(o), body = o + 8, stop = o + size, version = u8[body];
        if (size < 8 || stop > end) return;
        if (t === "moof") {
          f = { base: null, offset: 0, flags: null, defaults: null };
          walk(body, stop);
          add(f);
          f = null;
        } else if (t === "moov" || t === "trak" || t === "mdia" || t === "traf") walk(body, stop);
        else if (t === "mdhd" && stop >= body + 24) timescales.set(sb, dv.getUint32(body + (version ? 20 : 12)));
        else if (f && t === "tfdt" && stop >= body + (version ? 12 : 8))
          f.base = version ? dv.getUint32(body + 4) * 2 ** 32 + dv.getUint32(body + 8) : dv.getUint32(body + 4);
        else if (f && t === "tfhd" && stop >= body + 8) {
          const flags = dv.getUint32(body) & 0xffffff;
          const p = body + 8 + (flags & 0x1 ? 8 : 0) + (flags & 0x2 ? 4 : 0) + (flags & 0x8 ? 4 : 0) + (flags & 0x10 ? 4 : 0);
          if (flags & 0x20 && stop >= p + 4) f.defaults = dv.getUint32(p);
        } else if (f && t === "trun" && stop >= body + 8 && dv.getUint32(body + 4) > 0) {
          const flags = dv.getUint32(body) & 0xffffff;
          let p = body + 8 + (flags & 0x1 ? 4 : 0);
          if (flags & 0x4 && stop >= p + 4) f.flags = dv.getUint32(p);
          p += (flags & 0x4 ? 4 : 0) + (flags & 0x100 ? 4 : 0) + (flags & 0x200 ? 4 : 0);
          if (flags & 0x400 && stop >= p + 4 && !(flags & 0x4)) f.flags = dv.getUint32(p);
          p += flags & 0x400 ? 4 : 0;
          if (flags & 0x800 && stop >= p + 4) f.offset = version ? dv.getInt32(p) : dv.getUint32(p);
        }
        o = stop;
      }
    };
    if (u8.length >= 8 && ["ftyp", "moov", "styp", "sidx", "moof"].includes(type(0))) walk(0, u8.length);
  };

  const buffered = (el, time) => {
    const r = el.buffered;
    for (let i = 0; i < r.length; i++) if (r.start(i) <= time + 0.001 && time < r.end(i)) return true;
    return false;
  };

  // A pending seek of el goes to a keyframe once that is buffered.
  const settle = el => {
    const seek = pending.get(el);
    if (!seek) return;
    if (el.readyState > 0 && !el.seeking) return pending.delete(el); // it ended, or another took its place
    const source = sources.get(el.currentSrc), list = source && keyframes.get(source);
    if (!list) return;
    const before = list.filter(t => t <= seek.to + 0.001).pop(), after = list.find(t => t > seek.to + 0.001);
    if (before === undefined) return;
    if (seek.to - before <= NEAR) return pending.delete(el);
    let target = seek.to >= seek.from ? after : before;
    if (target === undefined && source.readyState === "ended") target = before; // in the last fragment
    if (target === undefined || !buffered(el, target)) return;
    pending.delete(el);
    moved.set(el, seek.to);
    current.set.call(el, target);
  };
  const settleAll = () => { for (const el of pending.keys()) settle(el); };

  const createObjectURL = URL.createObjectURL;
  URL.createObjectURL = function (object) {
    const url = createObjectURL.apply(this, arguments);
    if (object instanceof MediaSource) {
      sources.set(url, object);
      object.addEventListener("sourceclose", () => sources.delete(url));
      object.addEventListener("sourceended", settleAll);
    }
    return url;
  };

  const addSourceBuffer = MediaSource.prototype.addSourceBuffer;
  MediaSource.prototype.addSourceBuffer = function (type) {
    const sb = addSourceBuffer.call(this, type);
    if (/^video\/mp4/i.test(type)) {
      if (!keyframes.has(this)) keyframes.set(this, []);
      const list = keyframes.get(this), append = sb.appendBuffer;
      sb.appendBuffer = function (data) {
        try { parse(this, list, data); } catch (e) { /* not boxes: the page's data goes on as it is */ }
        return append.call(this, data);
      };
    }
    sb.addEventListener("updateend", settleAll);
    return sb;
  };
  document.addEventListener("seeked", e => { if (!e.target.seeking) pending.delete(e.target); }, true);
  document.addEventListener("emptied", e => pending.delete(e.target), true);

  Object.defineProperty(HTMLMediaElement.prototype, "currentTime", {
    get: current.get,
    set(time) {
      const from = current.get.call(this), to = Number(time), last = moved.get(this);
      current.set.call(this, time);
      moved.delete(this);
      pending.delete(this);
      // Left alone: a video that is no MediaSource of the page's, a nudge, and the page's seek back to
      // the time this script just moved away from, which would otherwise go back and forth.
      if (!sources.has(this.currentSrc) || !Number.isFinite(to) || Math.abs(to - from) < SMALL) return;
      if (last !== undefined && Math.abs(last - to) < 0.01) return;
      pending.set(this, { from, to });
      settle(this);
    },
  });
})();

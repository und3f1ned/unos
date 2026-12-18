// k1-tv: on a Raspberry Pi, a seek in YouTube lands on a keyframe (k1ext.c runs this in YouTube's
// main frame when K1_TV_KEYFRAME_SEEK is set, as Dockerfile.bcm2711 sets it; ADR-0522).
// A seek between two keyframes makes WebKit decode every frame from the keyframe before it, and
// YouTube's fragments are up to about 7 s long: at 1080p50 that is up to 350 frames, which the
// Pi's H.264 decoder needs up to 6 s for. While a seek is pending, YouTube appends the fragments
// around it again every second or two, and WebKit then starts the decoder over from the keyframe:
// the seek never ends, and the video stays black, as a video resumed where another device left it
// did. So a seek that would decode more than NEAR seconds goes on to the next keyframe when it goes
// forward, the one before when it goes back, as soon as both the sound and the picture there are
// buffered. The keyframes are the starts of the video's fMP4 fragments: each moof's tfdt, plus the
// first sample's composition offset (trun), in the track's timescale (the init segment's mdhd).
(() => {
  if (window.__k1Seek || !window.SourceBuffer || !window.MediaSource) return;
  Object.defineProperty(window, "__k1Seek", { value: true });
  const NEAR = 0.5;
  const keyframes = new WeakMap(); // the video SourceBuffer -> its keyframes' times, sorted
  const timescales = new WeakMap();
  const videos = new Set(); // the keyframe lists of the open MediaSources' video SourceBuffers
  const pending = new Map(); // a media element -> its seek: { from, to }
  const current = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "currentTime");

  // The boxes of an appended chunk that starts with one: the timescale of an init segment, the
  // presentation time of a fragment's first sample.
  const parse = (sb, data) => {
    const u8 = data instanceof ArrayBuffer ? new Uint8Array(data)
      : new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
    const type = o => String.fromCharCode(u8[o + 4], u8[o + 5], u8[o + 6], u8[o + 7]);
    let base = null, offset = 0;
    const walk = (start, end) => {
      for (let o = start; o + 8 <= end;) {
        const size = dv.getUint32(o), t = type(o), body = o + 8, stop = Math.min(end, o + size);
        if (size < 8) return;
        if (t === "moov" || t === "trak" || t === "mdia" || t === "moof" || t === "traf") walk(body, stop);
        else if (t === "mdhd" && stop >= body + 24) timescales.set(sb, dv.getUint32(body + (u8[body] ? 20 : 12)));
        else if (t === "tfdt" && stop >= body + (u8[body] ? 12 : 8))
          base = u8[body] ? dv.getUint32(body + 4) * 2 ** 32 + dv.getUint32(body + 8) : dv.getUint32(body + 4);
        else if (t === "trun" && stop >= body + 8) {
          const flags = dv.getUint32(body) & 0xffffff;
          let p = body + 8 + (flags & 1 ? 4 : 0) + (flags & 4 ? 4 : 0);
          p += (flags & 0x100 ? 4 : 0) + (flags & 0x200 ? 4 : 0) + (flags & 0x400 ? 4 : 0);
          if (flags & 0x800 && dv.getUint32(body + 4) > 0 && stop >= p + 4)
            offset = u8[body] ? dv.getInt32(p) : dv.getUint32(p);
        }
        o += size;
      }
    };
    if (u8.length < 8 || !["ftyp", "moov", "styp", "sidx", "moof"].includes(type(0))) return;
    walk(0, u8.length);
    const scale = timescales.get(sb);
    if (base === null || !scale) return;
    const time = (base + offset) / scale + sb.timestampOffset, list = keyframes.get(sb);
    if (!list.some(t => Math.abs(t - time) < 0.001)) {
      list.push(time);
      list.sort((a, b) => a - b);
    }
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
    for (const list of videos) {
      const before = list.filter(t => t <= seek.to + 0.001).pop(), after = list.find(t => t > seek.to + 0.001);
      if (before === undefined && after === undefined) continue;
      if (before !== undefined && seek.to - before <= NEAR) return pending.delete(el);
      const target = seek.to >= seek.from ? after : before;
      if (target === undefined || !buffered(el, target)) return;
      pending.delete(el);
      current.set.call(el, target);
      return;
    }
  };

  const addSourceBuffer = MediaSource.prototype.addSourceBuffer;
  MediaSource.prototype.addSourceBuffer = function (type) {
    const sb = addSourceBuffer.call(this, type);
    if (/^video\/mp4/i.test(type)) {
      const list = [];
      keyframes.set(sb, list);
      videos.add(list);
      this.addEventListener("sourceclose", () => videos.delete(list));
      const append = sb.appendBuffer;
      sb.appendBuffer = function (data) {
        try { parse(this, data); } catch (e) { /* not a box: part of a fragment's media data */ }
        return append.call(this, data);
      };
    }
    sb.addEventListener("updateend", () => { for (const el of pending.keys()) settle(el); });
    return sb;
  };
  document.addEventListener("seeked", e => pending.delete(e.target), true);
  document.addEventListener("emptied", e => pending.delete(e.target), true);

  Object.defineProperty(HTMLMediaElement.prototype, "currentTime", {
    get: current.get,
    set(time) {
      const from = current.get.call(this);
      current.set.call(this, time);
      if (String(this.currentSrc).startsWith("blob:") && Number.isFinite(Number(time))) {
        pending.set(this, { from, to: Number(time) });
        settle(this);
      }
    },
  });
})();

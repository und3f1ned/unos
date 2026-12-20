// unos-kiosk: the remote's keys in YouTube TV (kioskext.c runs this in YouTube's main frame, before its
// scripts). YouTube TV knows most of them itself: the arrows, OK (Enter), Back (Esc), DEL (which
// it takes as Back). These it does not know, or not as needed:
//   ▶❚❚   WebKit gives it as keyCode 250, which YouTube takes as play only: it becomes 179,
//         play/pause;
//   mic    (KEY_SEARCH, remote-keys.py): Search, as if its entry in the guide were clicked;
//   ≡      in a video: the subtitles on or off;
//   PAGE   in a video: YouTube's previous (or the start, without one) and next video, keyCodes
//          177 and 176; elsewhere three rows up or down;
//   DEL    in Search: the last letter out (the Backspace of YouTube's keyboard, which then has
//          the focus).
// YouTube's exit (Back on the home screen, then Exit) calls window.close(), which does nothing in
// Cog: it goes to unos-kiosk's menu instead. ?kiosk=search in the URL opens Search at once (the mic in
// unos-kiosk's own pages).
// And what the device can play: YouTube's player asks MediaSource.isTypeSupported with impossible
// values (width=99999, framerate=9999, cryptoblockformat=invalidformat...) to learn whether the
// browser checks a type's parameters. WebKit ignores them and says yes, so YouTube trusts none and
// serves at most 1080p and 30 fps. Here they are checked: at most the screen's size, 60 fps and
// 100 Mbit/s, and only the values that mean something; navigator.mediaCapabilities, which WPE
// lacks, answers the same. No HDR: Cog sends the display no HDR metadata, so that YouTube's HDR
// streams look washed out on it. YouTube tells them by the codec's transfer characteristics
// (vp09.PP.LL.DD.CC.cp.tc..., av01.P.LLT.DD.M.CCC.cp.tc...: 16 PQ, 18 HLG) or an eotf.
(() => {
  if (window.__kioskCaps || !window.MediaSource) return;
  Object.defineProperty(window, "__kioskCaps", { value: true });
  const its = MediaSource.isTypeSupported.bind(MediaSource);
  const LIMITS = { width: () => screen.width, height: () => screen.height, framerate: () => 60, bitrate: () => 1e8 };
  const VALUES = { "decode-to-texture": ["true", "false"], cryptoblockformat: ["subsample"], experimental: ["allowed"],
    tunnelmode: ["false"], eotf: ["bt709"] };
  const HDR_TC = ["16", "18"];
  const hdr = c => { const f = c.trim().split("."); return HDR_TC.includes(f[0] === "vp09" ? f[6] : f[0] === "av01" ? f[7] : ""); };
  const fits = (k, v) => !(LIMITS[k] && !(Number(v) <= LIMITS[k]())) && !(VALUES[k] && !VALUES[k].includes(v))
    && !(k === "codecs" && v.split(",").some(hdr));
  const supported = type => its(type) && String(type).split(";").slice(1).every(part => {
    const [k, v = ""] = part.split("=").map(s => s.trim().replace(/^"|"$/g, "").toLowerCase());
    return fits(k, v);
  });
  MediaSource.isTypeSupported = supported;
  if (!navigator.mediaCapabilities) {
    const info = c => {
      const v = c && c.video, t = (v || (c && c.audio) || {}).contentType;
      const ok = !!t && supported(t) && (!v || ["width", "height", "framerate", "bitrate"].every(k => !(k in v) || fits(k, v[k])))
        && !(v && (v.hdrMetadataType || (v.transferFunction && v.transferFunction !== "srgb")));
      return Promise.resolve({ supported: ok, smooth: ok, powerEfficient: ok });
    };
    const caps = { decodingInfo: info, encodingInfo: () => Promise.resolve({ supported: false, smooth: false, powerEfficient: false }) };
    Object.defineProperty(Navigator.prototype, "mediaCapabilities", { configurable: true, get: () => caps });
  }
})();
(() => {
  if (window.__kioskKeys) return;
  Object.defineProperty(window, "__kioskKeys", { value: true });
  const MENU = "http://127.0.0.1:8090/";
  const SEARCH_URL = "https://www.youtube.com/tv?kiosk=search";
  const log = (...a) => console.log("kiosk-keys: " + a.join(" "));
  const osd = text => window.kioskOsd && window.kioskOsd({ text });
  const player = () => document.querySelector(".html5-video-player");
  const watching = () => location.hash.startsWith("#/watch");
  const searching = () => location.hash.startsWith("#/search");
  const call = f => { try { return f(); } catch (e) { log("player:", e); } };

  window.close = () => { log("exit, to the menu"); location.href = MENU; };

  // A click as the mouse makes it: YouTube TV acts on the pointer's events, not on click() alone.
  function click(el) {
    const r = el.getBoundingClientRect();
    const o = { bubbles: true, cancelable: true, composed: true, view: window, button: 0, pointerType: "mouse",
      isPrimary: true, clientX: r.x + r.width / 2, clientY: r.y + r.height / 2 };
    const fire = t => el.dispatchEvent(t.startsWith("pointer") ? new PointerEvent(t, o) : new MouseEvent(t, o));
    ["pointerover", "pointerenter", "mouseover", "mouseenter", "pointermove", "mousemove"].forEach(fire);
    setTimeout(() => ["pointerdown", "mousedown", "pointerup", "mouseup", "click"].forEach(fire), 300);
  }
  function press(keyCode, name) {
    const t = document.activeElement || document.body;
    for (const type of ["keydown", "keyup"])
      t.dispatchEvent(new KeyboardEvent(type, { bubbles: true, cancelable: true, composed: true, keyCode, which: keyCode, key: name, code: name }));
  }
  function rows(keyCode, name, n) {
    press(keyCode, name);
    if (n > 1) setTimeout(() => rows(keyCode, name, n - 1), 120);
  }

  function openSearch() {
    const entries = [...document.querySelectorAll("ytlr-guide-entry-renderer")];
    const el = entries.find(e => /search|поиск/i.test(e.getAttribute("aria-label") || e.textContent)) || entries[0];
    if (el) click(el);
    return !!el;
  }
  function backspace() {
    const keys = [...document.querySelectorAll("ytlr-search-keyboard yt-keyboard-key")];
    const el = keys.find(k => /backspace|удал|стер/i.test(k.getAttribute("aria-label") || "")) || keys[7];
    if (el) click(el);  // the focus stays on it, as YouTube's focus follows the pointer
  }
  function subtitles(p) {
    if (!p.toggleSubtitlesOn) return;
    if (call(() => p.isSubtitlesOn())) call(() => p.setOption("captions", "track", {}));
    else call(() => p.toggleSubtitlesOn());
    setTimeout(() => osd(call(() => p.isSubtitlesOn()) ? "Субтитры включены" : "Субтитры выключены"), 300);
  }

  // keyCode -> what the key does on keydown here, or nothing to leave it to YouTube
  const KEYS = {
    250: e => e.code === "MediaPlayPause" && (() => press(179, "MediaPlayPause")),
    170: () => () => { if (!searching() && !openSearch()) location.href = SEARCH_URL; },
    93: () => watching() && player() && (() => subtitles(player())),
    33: () => watching() ? () => press(177, "MediaTrackPrevious") : () => rows(38, "ArrowUp", 3),
    34: () => watching() ? () => press(176, "MediaTrackNext") : () => rows(40, "ArrowDown", 3),
    8: () => searching() && backspace,
  };
  const taken = new Set();  // the keys whose keydown was taken: their keyup is too
  window.addEventListener("keydown", e => {
    if (!e.isTrusted || !KEYS[e.keyCode]) return;
    const act = KEYS[e.keyCode](e);
    if (!act) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    taken.add(e.keyCode);
    if (!e.repeat || e.keyCode === 33 || e.keyCode === 34) act();
  }, true);
  window.addEventListener("keyup", e => {
    if (!e.isTrusted || !taken.delete(e.keyCode)) return;
    e.preventDefault();
    e.stopImmediatePropagation();
  }, true);

  // ?kiosk=search: Search once the guide is there (within 30 s)
  if (/[?&]kiosk=search\b/.test(location.search)) {
    let tries = 60;
    const wait = setInterval(() => {
      if (document.querySelector("ytlr-guide-entry-renderer")) {
        clearInterval(wait);
        setTimeout(openSearch, 800);
      } else if (--tries <= 0) {
        clearInterval(wait);
      }
    }, 500);
  }
})();

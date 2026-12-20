// unos-kiosk: YouTube TV without ads, with SponsorBlock. kioskext.c runs this in YouTube's
// pages before their scripts. The TV app reads its JSON answers with JSON.parse (and fetch's
// json()): the player's answer lists the ads to play (adPlacements, adSlots,
// playerAds), and the home screen carries ad tiles (a masthead, adSlotRenderer).
// They are taken out before the app sees them. adBreakHeartbeatParams stays: the
// player needs it to stream (uBlock Origin keeps it too). Ads that still play are
// skipped in the player, below. DEBUG logs the app's requests, the ads in the
// player's answers and the player's state (docker logs unos-kiosk).
(() => {
  if (window.__kioskNoAds) return;
  Object.defineProperty(window, "__kioskNoAds", { value: true });
  const DEBUG = false;
  const log = (...a) => console.log("kiosk-noads: " + a.join(" "));
  const parse = JSON.parse;

  const AD_KEYS = ["adPlacements", "adSlots", "playerAds"];
  const AD_ITEMS = ["adSlotRenderer", "tvMastheadRenderer"];
  const MARK = /"(adPlacements|adSlots|playerAds|adSlotRenderer|tvMastheadRenderer)"/;
  const ODD = /ssap|stitch|heartbeat|adBreak|serverAd|dai/i;

  // What the ads are, before they go: their kinds and times, and keys that hint at
  // ads in the stream.
  function describe(o, seen, depth = 0) {
    if (!o || typeof o !== "object" || depth > 64) return;
    if (Array.isArray(o)) { for (const it of o) describe(it, seen, depth + 1); return; }
    for (const k in o) {
      if (ODD.test(k)) seen.add(k);
      if (k === "adPlacementConfig") {
        const c = o[k] || {}, t = c.adTimeOffset || {};
        seen.add("placement:" + c.kind + "@" + (t.offsetStartMilliseconds ?? "") + "-" + (t.offsetEndMilliseconds ?? ""));
      }
      if (k === "adPlacementRenderer" && o[k] && o[k].renderer) {
        seen.add("renderer:" + Object.keys(o[k].renderer).join("+"));
      }
      if (k === "daiConfig") {
        seen.add("daiConfig=" + JSON.stringify(o[k]).slice(0, 300));
      }
      describe(o[k], seen, depth + 1);
    }
  }

  // Removes the ad keys and ad items in place; counts them in `out`.
  function strip(o, out, depth = 0) {
    if (!o || typeof o !== "object" || depth > 64) return;
    if (Array.isArray(o)) {
      for (let i = o.length - 1; i >= 0; i--) {
        const it = o[i];
        const k = it && typeof it === "object" && !Array.isArray(it) && AD_ITEMS.find(k => k in it);
        if (k) { o.splice(i, 1); out[k] = (out[k] || 0) + 1; }
        else strip(it, out, depth + 1);
      }
      return;
    }
    for (const k of AD_KEYS) if (k in o) { delete o[k]; out[k] = (out[k] || 0) + 1; }
    for (const k in o) strip(o[k], out, depth + 1);
  }
  function clean(v, how) {
    if (!v || typeof v !== "object") return v;
    const vd = v.videoDetails || (v.playerResponse && v.playerResponse.videoDetails);
    let seen;
    if (DEBUG) { seen = new Set(); describe(v, seen); }
    const out = {};
    strip(v, out);
    const n = Object.keys(out).length;
    if (n || (DEBUG && (vd || seen.size)))
      log("took out", JSON.stringify(out), "(" + how + (vd ? " " + vd.videoId + " " + vd.lengthSeconds + "s" : "") + ")" +
          (DEBUG && seen.size ? " seen " + [...seen].join(" ") : ""));
    return v;
  }

  JSON.parse = function (text, reviver) {
    const v = parse.call(JSON, text, reviver);
    return typeof text === "string" && MARK.test(text) ? clean(v, "JSON.parse") : v;
  };
  if (window.Response) {
    const json = Response.prototype.json;
    Response.prototype.json = function () {
      return json.call(this).then(v => clean(v, "fetch"));
    };
  }

  // Ads that still play: cut into the stream on YouTube's side (the player's debug
  // line then says AD; uBlock Origin skips them the same way), or missed above. They
  // play muted and are skipped to their end as soon as the player shows them.
  const call = (f) => { try { return f(); } catch (e) { return undefined; } };
  const shown = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  let ytp = null, wasMuted = null, lastSkip = 0;
  setInterval(() => {
    if (!ytp || !ytp.isConnected) ytp = document.querySelector(".html5-video-player");
    const v = document.querySelector("video");
    if (!ytp || !v) return;
    const dbg = String(call(() => ytp.getStatsForNerds().debug_info) || "");
    const stitched = dbg.split(/,\s*/).includes("AD");
    if (!stitched && !/\bad-(showing|interrupting)\b/.test(ytp.className)) {
      if (wasMuted !== null) { v.muted = wasMuted; wasMuted = null; }
      return;
    }
    if (wasMuted === null) { wasMuted = v.muted; v.muted = true; }
    for (const b of document.querySelectorAll("ytlr-skip-button-renderer,ytlr-skip-ad-renderer,.ytp-ad-skip-button,.ytp-skip-ad-button"))
      if (shown(b)) b.click();
    const now = Date.now();
    if (now - lastSkip < 1000 || v.seeking || v.readyState < 2) return;
    lastSkip = now;
    if (stitched) {
      const ps = call(() => ytp.getProgressState());
      const end = ps && ps.duration > 0 ? ps.duration : call(() => ytp.getDuration());
      if (end > 0) { call(() => ytp.seekTo(end)); log("skipped an ad in the stream to " + end.toFixed(1) + "s (" + dbg.slice(0, 40) + ")"); }
    } else if (isFinite(v.duration) && v.duration > 0 && v.currentTime < v.duration - 0.5) {
      v.currentTime = v.duration;
      log("skipped an ad of " + v.duration.toFixed(1) + "s");
    }
  }, 500);

  // SponsorBlock (sponsor.ajay.app): the parts of a video that its users marked as a
  // sponsor's message, self-promotion, "subscribe" requests, intro, outro or, in music
  // videos, talk are skipped, with a note on the screen. The video is looked up by the
  // first 4 hex digits of its id's SHA-256, so the service does not learn which one.
  const SB_API = "https://sponsor.ajay.app/api/skipSegments/";
  const SB_SKIP = { sponsor: "спонсор", selfpromo: "самореклама", interaction: "просьба подписаться",
                    intro: "заставка", outro: "концовка", music_offtopic: "не музыка" };
  const SB_QUERY = "?categories=" + encodeURIComponent(JSON.stringify(Object.keys(SB_SKIP))) +
                   "&actionTypes=" + encodeURIComponent('["skip"]');
  const sbCache = new Map();      // video id -> [[start, end, category]] (null while loading)
  let sbNote = null, sbNoteTimer = 0, sbLast = 0, sbId = "", sbSince = 0, sbT = -1;

  function sbLoad(id) {
    sbCache.set(id, null);
    if (sbCache.size > 50) sbCache.delete(sbCache.keys().next().value);
    crypto.subtle.digest("SHA-256", new TextEncoder().encode(id))
      .then(h => fetch(SB_API + [...new Uint8Array(h)].slice(0, 2).map(b => b.toString(16).padStart(2, "0")).join("") + SB_QUERY))
      .then(r => r.status === 404 ? [] : r.ok ? r.text().then(t => parse.call(JSON, t)) : Promise.reject(new Error("HTTP " + r.status)))
      .then(all => {
        const mine = all.find(x => x.videoID === id);
        const segs = mine ? mine.segments.filter(x => x.actionType === "skip" && SB_SKIP[x.category])
          .map(x => [x.segment[0], x.segment[1], x.category]).filter(x => x[1] - x[0] >= 1) : [];
        sbCache.set(id, segs);
        if (segs.length) log("SponsorBlock: " + id + " " + segs.map(x => x[2] + " " + x[0].toFixed(0) + "-" + x[1].toFixed(0)).join(", "));
      })
      .catch(e => { log("SponsorBlock: " + id + " " + e); sbCache.set(id, []); });
  }
  function sbShow(text) {
    if (!sbNote) {
      sbNote = document.createElement("div");
      sbNote.style.cssText = "position:fixed;top:5vh;right:4vw;z-index:2147483647;padding:.6em 1.1em;" +
        "border-radius:.5em;background:rgba(0,0,0,.75);color:#fff;font:600 28px sans-serif;pointer-events:none";
    }
    sbNote.textContent = text;
    document.body.appendChild(sbNote);
    clearTimeout(sbNoteTimer);
    sbNoteTimer = setTimeout(() => sbNote.remove(), 3000);
  }
  setInterval(() => {
    const p = document.querySelector(".html5-video-player"), v = document.querySelector("video");
    const id = p && v && call(() => p.getVideoData().video_id), t = id ? call(() => p.getCurrentTime()) : -1;
    // Only once the video has played on for a second: a seek while WebKit's player is
    // still starting crashes its web process.
    const moving = id && !v.paused && !v.seeking && v.readyState >= 3 && !/\bad-(showing|interrupting)\b/.test(p.className) &&
      id === sbId && t > sbT;
    if (!moving) sbSince = Date.now();
    sbId = id || ""; sbT = t;
    if (!id) return;
    if (!sbCache.has(id)) { sbLoad(id); return; }
    const segs = sbCache.get(id);
    if (!segs || !(t >= 0) || Date.now() - sbSince < 1000 || Date.now() - sbLast < 1500) return;
    const hit = segs.find(x => t >= x[0] && t < x[1] - 0.5);
    if (!hit) return;
    sbLast = Date.now();
    call(() => p.seekTo(hit[1]));
    sbShow("Пропущено: " + SB_SKIP[hit[2]]);
    log("SponsorBlock: skipped " + hit[2] + " " + hit[0].toFixed(1) + "-" + hit[1].toFixed(1) + " in " + id);
  }, 250);

  if (DEBUG) {
    // The player requests: which client, screen and params the app sends.
    const PLAYER = /\/youtubei\/v1\/(player|get_watch|next)\b/;
    const describeReq = (how, url, body) => {
      let b;
      try { b = parse.call(JSON, body); } catch { return; }
      const c = (b.context && b.context.client) || {};
      const pc = (b.playbackContext && b.playbackContext.contentPlaybackContext) || {};
      log("request", how, String(url).replace(/\?.*/, ""), "client=" + c.clientName + "/" + c.clientVersion,
          "screen=" + c.clientScreen, "params=" + (b.params || ""), "video=" + (b.videoId || ""),
          "keys=" + Object.keys(b).join(","), "cpc=" + Object.keys(pc).join(","));
    };
    const paths = new Set();
    const note = (how, u, body) => { const p = how + " " + String(u).replace(/[?#].*/, "").replace(/^https:\/\/www\.youtube\.com/, "") + " " + (body == null ? "-" : typeof body === "string" ? "str" : Object.prototype.toString.call(body)); if (!paths.has(p)) { paths.add(p); log("path", p); } };
    const open = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function (m, u) { this.__kioskurl = u; return open.apply(this, arguments); };
    const send = XMLHttpRequest.prototype.send;
    XMLHttpRequest.prototype.send = function (body) {
      note("xhr", this.__kioskurl, body);
      if (PLAYER.test(String(this.__kioskurl)) && typeof body === "string") describeReq("xhr", this.__kioskurl, body);
      return send.apply(this, arguments);
    };
    const fetch0 = window.fetch;
    window.fetch = function (input, init) {
      const u = typeof input === "string" ? input : input && input.url;
      note("fetch", u, init && init.body);
      if (PLAYER.test(String(u))) {
        if (init && typeof init.body === "string") describeReq("fetch", u, init.body);
        else log("request fetch", String(u).replace(/\?.*/, ""), "body not a string");
      }
      return fetch0.apply(this, arguments);
    };

    // The player: its API, and whether it says an ad is playing.
    let player = null, last = "", ticks = 0;
    const call = (f) => { try { return f(); } catch (e) { return "!" + e.name; } };
    setInterval(() => {
      if (!player || !player.isConnected) {
        player = null;
        for (const el of document.querySelectorAll("[id*=player],[class*=player]"))
          if (typeof el.getAdState === "function" || typeof el.getStatsForNerds === "function") { player = el; break; }
        if (player) {
          const api = [];
          for (const k in player) if (/ad|nerd|stat|seek|debug|time|durat|video/i.test(k) && call(() => typeof player[k]) === "function") api.push(k);
          log("player has", ["getProgressState", "getStatsForNerds", "getPlayerResponse", "getDuration", "seekTo", "getVideoData", "getAdState"].filter(f => typeof player[f] === "function").join(","));
          log("player", player.tagName + "#" + player.id, "class=" + String(player.className).slice(0, 120), "api=" + api.join(","));
        }
      }
      const v = document.querySelector("video");
      const s = [];
      if (player) {
        if (player.getAdState) s.push("adState=" + call(() => player.getAdState()));
        if (player.getStatsForNerds) s.push("debug=" + call(() => String((player.getStatsForNerds() || {}).debug_info || "").split(", ").filter(x => !/^(s|t|b|pl_i|vir|or_p|vd):/.test(x)).join(",")));
        const cls = String(player.className).match(/\bad-[\w-]+/g);
        if (cls) s.push("class=" + cls.join(","));
      }
      const vis = [];
      for (const el of document.querySelectorAll("ytlr-ad-attribution,ytlr-ad-notify,ytlr-skip-ad-renderer,ytlr-skip-button-renderer,ytlr-ad-badge-renderer,ytlr-ad-preview-renderer,.ytp-ad-text")) {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== "hidden") vis.push(el.tagName.toLowerCase() + (el.textContent.trim() ? "[" + el.textContent.trim().slice(0, 30) + "]" : ""));
      }
      if (vis.length) s.push("dom=" + vis.join(","));
      const st = s.join(" ");
      const times = v ? "t=" + v.currentTime.toFixed(1) + "/" + (v.duration || 0).toFixed(1) +
        (player && player.getCurrentTime ? " pt=" + call(() => Number(player.getCurrentTime()).toFixed(1)) + "/" + call(() => Number(player.getDuration()).toFixed(1)) : "") +
        (v.paused ? " paused" : "") : "no video";
      if (st !== last) {
        last = st;
        log("state", st || "-", times);
        if (/adState=[^-]|SSAP|AD|class=|dom=/.test(st)) {
          const tags = new Set();
          for (const el of document.querySelectorAll("*")) if (/(^|-)ad(-|$)|ads?-/i.test(el.tagName)) tags.add(el.tagName.toLowerCase());
          log("ad elements", [...tags].join(",") || "-");
        }
      } else if (v && !v.paused && ++ticks % 20 === 0) log("tick", st || "-", times);
    }, 500);
  }
  log("on " + location.href);
})();

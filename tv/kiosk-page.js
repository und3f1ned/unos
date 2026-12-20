// unos-kiosk: in every page (kioskext.c runs it first). window.kioskOsd(message) shows a message on the
// screen for 2 s: JSON {text, bar} (bar: 0-100, a level drawn under the text), or plain text.
// kiosk-keys.py's messages (the sound's level) come to it through kioskext.c.
// And the air mouse's clicks: Cog's DRM platform gives WebKit the mouse's buttons as no button
// (the evdev code, BTN_LEFT, where WPE wants 1), so that the page gets pointerdown, mousedown and
// mouseup, which 0, but neither pointerup nor click. They are added here.
(() => {
  if (window.kioskOsd) return;
  let box, timer;
  function show(message) {
    let m = message;
    if (typeof m === "string") { try { m = JSON.parse(m); } catch (e) { m = { text: m }; } }
    if (!box) {
      box = document.createElement("div");
      box.style.cssText = "position:fixed;top:6vh;left:50%;transform:translateX(-50%);z-index:2147483647;" +
        "min-width:18vw;padding:1.6vh 2.4vw;border-radius:1.2vh;background:rgba(0,0,0,.8);color:#fff;" +
        "font:600 3.2vh 'Noto Sans','DejaVu Sans',sans-serif;text-align:center;pointer-events:none";
      box.innerHTML = '<div></div><div style="margin-top:1.2vh;height:.9vh;border-radius:.45vh;' +
        'background:rgba(255,255,255,.25);overflow:hidden"><i style="display:block;height:100%;background:#e53935"></i></div>';
    }
    box.firstChild.textContent = m.text || "";
    box.lastChild.style.display = typeof m.bar === "number" ? "block" : "none";
    box.lastChild.firstChild.style.width = Math.max(0, Math.min(100, m.bar || 0)) + "%";
    (document.body || document.documentElement).appendChild(box);
    clearTimeout(timer);
    timer = setTimeout(() => box.remove(), 2000);
  }
  Object.defineProperty(window, "kioskOsd", { value: show });

  let down = null;
  addEventListener("mousedown", e => { if (e.isTrusted && e.which === 0) down = e.target; }, true);
  addEventListener("mouseup", e => {
    if (!e.isTrusted || e.which !== 0 || !down) return;
    const target = down;
    down = null;
    const o = { bubbles: true, cancelable: true, composed: true, view: window, button: 0,
      clientX: e.clientX, clientY: e.clientY, screenX: e.screenX, screenY: e.screenY };
    target.dispatchEvent(new PointerEvent("pointerup", { ...o, pointerType: "mouse", isPrimary: true }));
    if (target === e.target || target.contains(e.target)) target.dispatchEvent(new MouseEvent("click", o));
  }, true);
})();

(() => {
  if (window.__qrfx) return;
  window.__qrfx = true;
  const R = (a, b) => a + Math.random() * (b - a);
  const COL = ["#C6FF3D", "#5CE1FF", "#FF7AD9", "#FFC247", "#fff"];
  const pick = a => a[Math.floor(Math.random() * a.length)];
  function bit(x, y, css, frames, ms, text) {
    const e = document.createElement("div");
    e.textContent = text || "";
    e.style.cssText = `position:fixed;left:${x}px;top:${y}px;pointer-events:none;z-index:999999;${css}`;
    document.body.appendChild(e);
    e.animate(frames, {duration: ms, easing: "cubic-bezier(.2,.7,.4,1)", fill: "forwards"})
      .onfinish = () => e.remove();
  }
  const move = (dx, dy, rot = 0, s = 1) => `translate(-50%,-50%) translate(${dx}px,${dy}px) rotate(${rot}deg) scale(${s})`;
  function fly(x, y, n, dist, make, fall = 0) {
    for (let i = 0; i < n; i++) {
      const a = R(0, 6.28), d = R(dist / 3, dist);
      const [css, text] = make();
      bit(x, y, css, [{transform: move(0, 0), opacity: 1},
        {transform: move(Math.cos(a) * d, Math.sin(a) * d + fall, R(-360, 360), .6), opacity: 0}], R(600, 1100), text);
    }
  }
  function rings(x, y) {
    for (let i = 0; i < 3; i++)
      setTimeout(() => bit(x, y, `width:40px;height:40px;border-radius:50%;border:3px solid ${pick(COL)}`,
        [{transform: move(0, 0), opacity: 1}, {transform: move(0, 0, 0, 7), opacity: 0}], 700), i * 130);
  }
  const effects = [
    function glass(x, y) {
      for (let i = 0; i < 14; i++)  // cracks
        bit(x, y, `width:${R(60, 190)}px;height:2px;background:linear-gradient(90deg,#fff,transparent);transform-origin:0 50%`,
          [{transform: `rotate(${i * 26 + R(-8, 8)}deg) scaleX(0)`, opacity: 1},
           {transform: `rotate(${i * 26}deg) scaleX(1)`, opacity: 1, offset: .25},
           {transform: `rotate(${i * 26}deg) scaleX(1)`, opacity: 0}], 800);
      fly(x, y, 28, 180, () => [`width:${R(10, 34)}px;height:${R(10, 34)}px;background:linear-gradient(135deg,#ffffffee,#9fe8ff55);` +
        `clip-path:polygon(${R(0, 50)}% 0,100% ${R(20, 80)}%,${R(0, 60)}% 100%)`], 220);
    },
    rings,
    (x, y) => fly(x, y, 50, 190, () => [`width:8px;height:14px;background:${pick(COL)}`], 160),
    (x, y) => fly(x, y, 18, 170, () => [`font-size:${R(18, 34)}px`, pick(["🎉", "✨", "💥", "🚀", "💎", "🔥", "🌈"])]),
    (x, y) => {  // fireworks
      for (let k = 0; k < 3; k++)
        setTimeout(() => {
          const c = pick(COL);
          fly(x + R(-110, 110), y + R(-140, 20), 22, 90, () => [`width:7px;height:7px;border-radius:50%;background:${c};box-shadow:0 0 10px ${c}`]);
        }, k * 220);
    },
    (x, y) => {  // bubbles
      for (let i = 0; i < 16; i++) {
        const s = R(10, 32);
        bit(x + R(-60, 60), y, `width:${s}px;height:${s}px;border-radius:50%;border:2px solid #fff;background:#ffffff22`,
          [{transform: move(0, 0), opacity: 1}, {transform: move(R(-40, 40), R(-260, -100)), opacity: 0}], R(800, 1400));
      }
    },
  ];
  let last = -1;
  document.addEventListener("click", ev => {
    const b = ev.target.closest("button, .stLinkButton a");
    if (!b || window.__qrfxOff || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const r = b.getBoundingClientRect();
    const x = ev.clientX || r.left + r.width / 2, y = ev.clientY || r.top + r.height / 2;
    let i;
    do { i = Math.floor(Math.random() * effects.length); } while (i === last);
    effects[last = i](x, y);
    b.animate([{transform: "scale(.9)"}, {transform: "scale(1.06)"}, {transform: "scale(1)"}], 300);
  }, true);
})();

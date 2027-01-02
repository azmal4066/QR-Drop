(() => {
  const ON = __ON__;
  if (!ON || matchMedia('(prefers-reduced-motion: reduce)').matches) { window.qrfx?.stop(); return; }
  if (window.qrfx) return;  // already running: keep it across Streamlit reruns

  const cv = document.createElement('canvas');
  cv.id = 'qrfx';
  // "screen" only adds light, so white areas (the QR ticket) stay white
  cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:999;mix-blend-mode:screen';
  document.body.appendChild(cv);
  const ctx = cv.getContext('2d');
  let W, H, raf, frame = 0, warp = 0, col = ['#2EE6FF', '#FF4FD8', '#C6FF3D'];
  const mouse = { x: -999, y: -999 };
  let stars = [], sparks = [], rings = [], meteors = [];
  const rnd = (a, b) => a + Math.random() * (b - a);
  const pick = () => col[Math.random() * col.length | 0];

  function resize() {
    const d = Math.min(devicePixelRatio || 1, 1.5);
    W = innerWidth; H = innerHeight;
    cv.width = W * d; cv.height = H * d;
    ctx.setTransform(d, 0, 0, d, 0, 0);
    stars = Array.from({ length: Math.min(110, W * H / 11000 | 0) }, () =>
      ({ x: rnd(0, W), y: rnd(0, H), vx: rnd(-.3, .3), vy: rnd(-.3, .3), r: rnd(.6, 2.2), c: Math.random() * 3 | 0 }));
  }

  function burst(x, y, n, power) {
    for (let i = 0; i < n && sparks.length < 600; i++) {
      const a = rnd(0, 6.283), s = rnd(1, power);
      sparks.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 1, fade: rnd(.012, .028), c: pick() });
    }
  }
  const fireworks = () => [0, 220, 440, 700].forEach(t =>
    setTimeout(() => window.qrfx && burst(rnd(W * .15, W * .85), rnd(H * .12, H * .55), 80, 7), t));

  function line(x1, y1, x2, y2, c, alpha, width) {
    ctx.globalAlpha = alpha; ctx.strokeStyle = c; ctx.lineWidth = width;
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  }
  function dot(x, y, r, c, alpha) {
    ctx.globalAlpha = alpha; ctx.fillStyle = c;
    ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill();
  }

  function tick() {
    raf = requestAnimationFrame(tick);
    if (frame++ % 20 === 0) {  // follow the selected theme
      const s = getComputedStyle(document.documentElement);
      col = ['--cyan', '--pink', '--lime'].map((v, i) => s.getPropertyValue(v).trim() || col[i]);
      warp = document.querySelector('[data-testid="stSpinner"]') ? 1 : Math.max(0, warp - .34);
    }
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'lighter';

    stars.forEach((p, i) => {
      const dx = p.x - mouse.x, dy = p.y - mouse.y, d = Math.hypot(dx, dy);
      if (d < 120 && d > 0) { p.x += dx / d * 2.5; p.y += dy / d * 2.5; }
      if (warp) {  // hyperspace while a file is processing
        const wx = p.x - W / 2, wy = p.y - H / 2;
        line(p.x, p.y, p.x + wx * .18, p.y + wy * .18, col[p.c], .7, p.r);
        p.x += wx * .06; p.y += wy * .06;
        if (p.x < 0 || p.x > W || p.y < 0 || p.y > H) { p.x = W / 2 + rnd(-80, 80); p.y = H / 2 + rnd(-80, 80); }
      } else {
        p.x = (p.x + p.vx + W) % W; p.y = (p.y + p.vy + H) % H;
        for (let j = i + 1; j < stars.length; j++) {
          const q = stars[j], gap = Math.hypot(p.x - q.x, p.y - q.y);
          if (gap < 95) line(p.x, p.y, q.x, q.y, col[p.c], (1 - gap / 95) * .22, 1);
        }
        if (d < 170) line(p.x, p.y, mouse.x, mouse.y, col[p.c], (1 - d / 170) * .5, 1);
      }
      dot(p.x, p.y, p.r, col[p.c], .75);
    });

    if (Math.random() < .008) meteors.push({ x: rnd(0, W), y: -20, v: rnd(9, 15) });
    meteors = meteors.filter(m => m.y < H + 100);
    meteors.forEach(m => {
      for (let k = 0; k < 10; k++) line(m.x - k * 8, m.y - k * 5, m.x - (k + 1) * 8, m.y - (k + 1) * 5, col[0], .7 - k * .07, 2.5);
      m.x += m.v; m.y += m.v * .62;
    });

    sparks = sparks.filter(s => s.life > 0);
    sparks.forEach(s => {
      line(s.x, s.y, s.x - s.vx * 2.5, s.y - s.vy * 2.5, s.c, s.life, 2);
      dot(s.x, s.y, 2.2 * s.life, s.c, s.life);
      s.x += s.vx; s.y += s.vy; s.vx *= .97; s.vy = s.vy * .97 + .06; s.life -= s.fade;
    });

    rings = rings.filter(r => r.life > 0);
    rings.forEach(r => {
      ctx.globalAlpha = r.life; ctx.strokeStyle = r.c; ctx.lineWidth = 5 * r.life;
      ctx.beginPath(); ctx.arc(r.x, r.y, (1 - r.life) * 130, 0, 6.283); ctx.stroke();
      r.life -= .035;
    });
    if (mouse.x > 0) {
      const g = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, 90);
      g.addColorStop(0, col[0]); g.addColorStop(1, 'transparent');
      ctx.globalAlpha = .18; ctx.fillStyle = g; ctx.fillRect(mouse.x - 90, mouse.y - 90, 180, 180);
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }

  let tilted = null;
  const untilt = () => { if (tilted) tilted.style.transform = ''; tilted = null; };
  const move = e => {
    mouse.x = e.clientX; mouse.y = e.clientY;
    if (sparks.length < 300) sparks.push({ x: e.clientX, y: e.clientY, vx: rnd(-1, 1), vy: rnd(-1, 1), life: .7, fade: .03, c: pick() });
    const t = e.target.closest?.('.ticket, .scan, .st-key-go_send button, .st-key-go_get button');
    if (t !== tilted) untilt();
    if (!t) return;
    tilted = t;
    const b = t.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
    t.style.transform = `perspective(700px) rotateX(${(.5 - y) * 14}deg) rotateY(${(x - .5) * 14}deg)`;
    t.style.setProperty('--mx', x * 100 + '%'); t.style.setProperty('--my', y * 100 + '%');
  };
  const down = e => {
    mouse.x = e.clientX; mouse.y = e.clientY;
    burst(e.clientX, e.clientY, 34, 6);
    rings.push({ x: e.clientX, y: e.clientY, life: 1, c: pick() });
  };
  const leave = () => { mouse.x = mouse.y = -999; untilt(); };
  const up = e => { if (e.pointerType === 'touch') leave(); };

  // fireworks once for each new QR ticket or received file
  const seen = new Set();
  const watch = new MutationObserver(() => {
    const img = document.querySelector('.ticket img');
    const ready = [...document.querySelectorAll('[data-testid="stAlertContentSuccess"]')].map(a => a.textContent);
    [img?.src, ...ready].filter(Boolean).forEach(k => { if (!seen.has(k)) { seen.add(k); fireworks(); } });
  });

  const events = [[window, 'resize', resize], [document, 'pointermove', move], [document, 'pointerdown', down],
    [document, 'pointerup', up], [document, 'pointercancel', leave], [document.documentElement, 'pointerleave', leave]];
  events.forEach(([t, n, f]) => t.addEventListener(n, f, { passive: true }));
  window.qrfx = { stop() {
    cancelAnimationFrame(raf); watch.disconnect(); untilt(); cv.remove();
    events.forEach(([t, n, f]) => t.removeEventListener(n, f));
    delete window.qrfx;
  } };
  watch.observe(document.body, { childList: true, subtree: true });
  resize(); tick();
})();

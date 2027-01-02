(() => {
  // copy protection: stays on even when animations are off
  if (!window.qrlock) {
    window.qrlock = true;
    const stop = e => { e.preventDefault(); e.stopPropagation(); };
    ['copy', 'cut', 'dragstart'].forEach(n => document.addEventListener(n, stop, true));
    document.addEventListener('contextmenu', stop, true);
    document.addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && ['c', 'x', 's', 'u', 'p'].includes(e.key.toLowerCase())) stop(e);
    }, true);
  }

  const ON = __ON__;
  if (!ON || matchMedia('(prefers-reduced-motion: reduce)').matches) { window.qrfx?.stop(); return; }
  if (window.qrfx) return;  // already running: keep it across Streamlit reruns

  const cv = document.createElement('canvas');
  cv.id = 'qrfx';
  // "screen" only adds light, so white areas (the QR ticket) stay white
  cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:999;mix-blend-mode:screen';
  document.body.appendChild(cv);
  const ctx = cv.getContext('2d');
  let W, H, raf, frame = 0, warp = 0, intro = 90, flash = 0, drag = 0, trail = [], rockets = [], camX = 0, camY = 0, tilt = null, held = 0, hot = null, last = 0, slow = 16, col = ['#2EE6FF', '#FF4FD8', '#C6FF3D'];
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
      sparks.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 1, fade: rnd(.01, .024), c: pick(), sq: i % 3 === 0 });
    }
  }
  const fireworks = () => {
    for (let i = 0; i < 6; i++) rockets.push({ x: rnd(W * .12, W * .88), y: H + i * 90, top: rnd(H * .1, H * .5), c: pick() });
  };

  function aurora() {
    col.forEach((c, i) => {
      ctx.beginPath();
      for (let x = -20; x <= W + 40; x += 40)
        ctx.lineTo(x, H * (.1 + i * .07) + Math.sin(x / 190 + frame / (55 + i * 15) + i * 2) * 45);
      ctx.strokeStyle = c;
      [[90, .025], [46, .035], [14, .05]].forEach(([w, al]) => { ctx.lineWidth = w; ctx.globalAlpha = al; ctx.stroke(); });
    });
  }

  const deep = Array.from({ length: 160 }, () => ({ x: rnd(-1, 1), y: rnd(-1, 1), z: rnd(.05, 1) }));
  function space() {  // 3D view: the camera follows the mouse, or the phone when it tilts
    const aim = tilt || (mouse.x > 0 ? { x: mouse.x / W - .5, y: mouse.y / H - .5 } : { x: Math.sin(frame / 180) * .2, y: 0 });
    camX += (aim.x - camX) * .05; camY += (aim.y - camY) * .05;
    const cx = W / 2 - camX * W * .35, cy = H / 2 - camY * H * .35;
    deep.forEach((p, i) => {  // stars flying past the viewer
      const old = p.z;
      p.z -= .006;
      if (p.z < .05) { p.z = 1; return; }
      const at = z => [cx + p.x * W * .28 / z, cy + p.y * H * .28 / z];
      line(...at(old), ...at(p.z), col[i % 3], 1 - p.z, (1 - p.z) * 3);
    });
    for (let n = 0; n < 8; n++) {  // neon tunnel
      const z = 1 - ((frame / 260 + n / 8) % 1), r = Math.min(W, H) * .22 / (z + .08);
      const mx = cx - camX * (1 - z) * 160, my = cy - camY * (1 - z) * 160;
      ctx.beginPath();
      for (let k = 0; k <= 6; k++) ctx.lineTo(mx + Math.cos(k * 1.047 + frame / 400) * r, my + Math.sin(k * 1.047 + frame / 400) * r);
      ctx.strokeStyle = col[n % 3]; ctx.lineWidth = (1 - z) * 3; ctx.globalAlpha = (1 - z) * z * 1.2; ctx.stroke();
    }
  }

  function grid() {  // neon floor running towards the viewer
    const top = H * .8, depth = H - top;
    for (let i = 0; i < 9; i++) {
      const t = ((i + (frame % 60) / 60) / 9) ** 2;
      line(0, top + t * depth, W, top + t * depth, col[1], t * .35, 1);
    }
    for (let i = -10; i <= 10; i++) line(W / 2 - camX * W * .35 + i * W / 40, top, W / 2 + i * W / 7, H, col[0], .14, 1);
  }

  function cubes() {  // wireframe 3D cubes tumbling in the side space
    [[.07, .3, 26], [.93, .22, 34], [.09, .72, 40], [.91, .68, 24]].forEach(([fx, fy, size], n) => {
      const a = frame / 70 + n, b = frame / 95 + n * 2;
      const pts = [...Array(8)].map((_, i) => {
        const x = i & 1 ? 1 : -1, y = i & 2 ? 1 : -1, z = i & 4 ? 1 : -1;
        const x1 = x * Math.cos(a) - z * Math.sin(a), z1 = x * Math.sin(a) + z * Math.cos(a);
        const y1 = y * Math.cos(b) - z1 * Math.sin(b), z2 = y * Math.sin(b) + z1 * Math.cos(b);
        const k = size * 3.5 / (3.5 + z2);
        return [W * fx + x1 * k, H * fy + y1 * k + Math.sin(a) * 18];
      });
      pts.forEach((q, i) => [1, 2, 4].forEach(bit => {
        if (!(i & bit)) line(...q, ...pts[i | bit], col[n % 3], .45, 1.5);
      }));
    });
  }

  function bolt(x1, y1, x2, y2, c) {
    let x = x1, y = y1;
    for (let i = 1; i <= 9; i++) {
      const j = i < 9 ? 14 : 0, nx = x1 + (x2 - x1) * i / 9 + rnd(-j, j), ny = y1 + (y2 - y1) * i / 9 + rnd(-j, j);
      line(x, y, nx, ny, c, .25, 7); line(x, y, nx, ny, '#fff', .8, 1.5);
      x = nx; y = ny;
    }
  }

  function portal(el) {  // spinning rings over the upload box
    const b = el.getBoundingClientRect();
    if (b.bottom < 0 || b.top > H) return;
    for (let i = 0; i < 3; i++) {
      ctx.strokeStyle = col[i]; ctx.lineWidth = 2; ctx.globalAlpha = drag ? .9 : .35;
      const r = Math.max(8, b.height / 2 - i * 9), a = frame / (drag ? 6 : 30) * (i % 2 ? -1 : 1);
      ctx.beginPath(); ctx.arc(b.left + 48, b.top + b.height / 2, r, a, a + 4); ctx.stroke();
      ctx.beginPath(); ctx.arc(b.right - 48, b.top + b.height / 2, r, -a, 4 - a); ctx.stroke();
    }
  }

  function supernova(x, y) {
    burst(x, y, 220, 14);
    [0, 1, 2].forEach(i => rings.push({ x, y, life: 1 + i * .3, c: col[i] }));
    flash = .35;
    document.querySelector('.block-container')?.animate(
      [0, -9, 8, -6, 5, -2, 0].map(v => ({ transform: `translate(${v}px,${-v / 2}px)` })), 420);
  }

  function rain() {  // falling QR bits down both sides
    const side = Math.max(60, (W - 720) / 2);
    for (let i = 0; i < 12; i++) {
      const x = i % 2 ? 10 + (i * 37 % side) : W - 10 - (i * 37 % side);
      const head = (frame * (3 + i % 4) + i * 173) % (H + 200);
      ctx.fillStyle = col[i % 3];
      for (let n = 0; n < 10; n++) { ctx.globalAlpha = .5 - n * .05; ctx.fillRect(x, head - n * 14, 8, 8); }
    }
  }

  // original block fighters: frog, toaster robot, mushroom and penguin
  const blocks = [
    ['.WW....WW.', '.WK....KW.', 'GGGGGGGGGG', 'GKKKKKKKKG', 'GGLLLLLLGG', '.GLLLLLLG.', 'GG.GGGG.GG'],
    ['..OO..OO..', '.SSSSSSSS.', 'SSSSSSSSSS', 'SSKSSSSKSS', 'SSSSSSSSOS', 'SSSKKKKSSS', '.SS....SS.'],
    ['...RRRR...', '.RRWRRRRR.', 'RRRRRRWWRR', 'RWWRRRRRRR', '...CCCC...', '...CKCK...', '..CCCCCC..'],
    ['...BBBB...', '..BWKBKW..', '..BBOOBB..', '.BBWWWWBB.', 'BBWWWWWWBB', '..BWWWWB..', '..OO..OO..']
  ];
  const ink = { W: '#fff', K: '#223', G: '#3fbf5a', L: '#c8f08a', O: '#ff9d2e', S: '#b9c4d6', R: '#e0488b', C: '#f3dfb8', B: '#3b6fd8' };

  function fighter(i, x, y, k) {
    const size = 7 * k, step = Math.sin(frame / 7 + i) * 3;
    const ox = -camX * size * 1.6, oy = -camY * size * 1.6;  // side faces turn with the camera
    for (let layer = 4; layer >= 0; layer--) {
      ctx.globalAlpha = layer ? .22 : .95;
      blocks[i].forEach((row, r) => [...row].forEach((ch, c) => {
        if (ch === '.') return;
        ctx.fillStyle = ink[ch];
        ctx.fillRect(x + (c - 5) * size + ox * layer / 2, y + (r - 3.5) * size + oy * layer / 2 + (r === 6 ? (c < 5 ? step : -step) : 0), size + .5, size + .5);
      }));
    }
  }

  function battle() {
    const k = Math.max(.6, Math.min(1.3, W / 900));
    const f = blocks.map((_, i) => {  // two on each side, circling and lunging
      const left = i % 2 === 0, lunge = Math.max(0, Math.sin(frame / 60 + i * 1.7)) ** 6;
      const x = W * (left ? .12 : .88) + Math.sin(frame / 47 + i * 2) * W * .07 + (left ? 1 : -1) * lunge * W * .16;
      return { x, y: H * (i < 2 ? .3 : .68) + Math.cos(frame / 38 + i) * H * .1, face: left ? 1 : -1, c: col[i % 3] };
    });
    f.forEach((p, i) => fighter(i, p.x - camX * 70, p.y - camY * 70, k * (1.15 + Math.sin(frame / 80 + i * 1.6) * .45)));
    const turn = frame / 55 | 0, t = frame % 55;
    const a = f[turn % 4], b = f[(turn + (turn % 2 ? 3 : 1)) % 4];
    if (t < 20) {  // attack: a beam travels across to the rival
      const head = t / 20, tail = Math.max(0, head - .35);
      const at = q => [a.x + (b.x - a.x) * q, a.y + (b.y - a.y) * q];
      bolt(...at(tail), ...at(head), a.c);
      dot(...at(head), 9, a.c, .9);
    } else if (t === 20) {
      burst(b.x, b.y, 45, 6); rings.push({ x: b.x, y: b.y, life: 1, c: a.c });
    }
  }

  function orbit(el, i) {  // comets circling the logo and the QR ticket
    const b = el.getBoundingClientRect();
    if (b.bottom < 0 || b.top > H) return;
    const rx = b.width / 2 + 18, ry = b.height / 2 + 18, cx = b.left + b.width / 2, cy = b.top + b.height / 2;
    for (let k = 0; k < 3; k++) for (let n = 0; n < 14; n++) {
      const a = frame / 35 + k * 2.094 - n * .045 + i;
      dot(cx + Math.cos(a) * rx, cy + Math.sin(a) * ry, 3.5 - n * .22, col[k], 1 - n / 14);
    }
  }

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
    const now = performance.now();
    slow = slow * .95 + Math.min(now - (last || now), 100) * .05; last = now;
    const lite = slow > 30;
    if (!lite) { aurora(); space(); cubes(); rain(); }
    grid(); battle();
    const hyper = warp || intro-- > 0;

    stars.forEach((p, i) => {
      const dx = p.x - mouse.x, dy = p.y - mouse.y, d = Math.hypot(dx, dy);
      if (d < 120 && d > 0) { p.x += dx / d * 2.5; p.y += dy / d * 2.5; }
      if (drag) {  // vortex pulls everything to a dragged file
        p.x += -dx * .03 - dy * .04; p.y += -dy * .03 + dx * .04;
        if (d < 25) { p.x = rnd(0, W); p.y = rnd(0, H); }
        line(p.x, p.y, p.x - dy * .12, p.y + dx * .12, col[p.c], .5, p.r);
      } else if (hyper) {  // hyperspace while a file is processing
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

    rockets = rockets.filter(r => {
      r.y -= 13;
      line(r.x, r.y, r.x, r.y + 45, r.c, .9, 3);
      if (r.y > r.top) return true;
      burst(r.x, r.y, 90, 8); rings.push({ x: r.x, y: r.y, life: 1, c: r.c }); flash = .22;
      return false;
    });

    sparks = sparks.filter(s => s.life > 0);
    sparks.forEach(s => {
      line(s.x, s.y, s.x - s.vx * 2.5, s.y - s.vy * 2.5, s.c, s.life, 2);
      if (s.sq) { ctx.globalAlpha = s.life; ctx.fillStyle = s.c; ctx.fillRect(s.x - 4, s.y - 4, 8, 8); }
      else dot(s.x, s.y, 2.2 * s.life, s.c, s.life);
      s.x += s.vx; s.y += s.vy; s.vx *= .97; s.vy = s.vy * .97 + .06; s.life -= s.fade;
    });

    rings = rings.filter(r => r.life > 0);
    rings.forEach(r => {
      ctx.globalAlpha = r.life; ctx.strokeStyle = r.c; ctx.lineWidth = 5 * r.life;
      ctx.beginPath(); ctx.arc(r.x, r.y, (1 - r.life) * 130, 0, 6.283); ctx.stroke();
      r.life -= .035;
    });
    document.querySelectorAll('.scan, .ticket').forEach(orbit);
    document.querySelectorAll('[data-testid="stFileUploaderDropzone"]').forEach(portal);
    if (hot?.isConnected && !lite) {
      const b = hot.getBoundingClientRect();
      [[b.left, b.top], [b.right, b.bottom]].forEach(([x, y], i) => bolt(mouse.x, mouse.y, x, y, col[i]));
    }
    if (held) {  // press and hold to charge, release for a supernova
      const power = Math.min((now - held) / 1200, 1);
      if (power > .25) for (let i = 0; i < 3; i++) {
        const a = rnd(0, 6.283), r = 40 + power * 70;
        bolt(mouse.x, mouse.y, mouse.x + Math.cos(a) * r, mouse.y + Math.sin(a) * r, col[i]);
        dot(mouse.x, mouse.y, power * 14, col[i], .4);
      }
    }
    if (mouse.x > 0) trail.push({ ...mouse });
    if (trail.length > 18 || (mouse.x <= 0 && trail.length)) trail.shift();
    trail.slice(1).forEach((q, i) => line(trail[i].x, trail[i].y, q.x, q.y, col[(i + frame >> 3) % 3], i / 18, i * .55));
    if (flash > 0) { ctx.globalAlpha = flash; ctx.fillStyle = col[1]; ctx.fillRect(0, 0, W, H); flash -= .02; }
    if (mouse.x > 0) {
      const g = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, 90);
      g.addColorStop(0, col[0]); g.addColorStop(1, 'transparent');
      ctx.globalAlpha = .18; ctx.fillStyle = g; ctx.fillRect(mouse.x - 90, mouse.y - 90, 180, 180);
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    document.querySelectorAll('.ticket img').forEach(img => {  // keep the QR clear for scanning
      const b = img.getBoundingClientRect();
      ctx.clearRect(b.left, b.top, b.width, b.height);
    });
  }

  let tilted = null;
  const untilt = () => { if (tilted) tilted.style.transform = ''; tilted = null; };
  const move = e => {
    mouse.x = e.clientX; mouse.y = e.clientY;
    if (sparks.length < 300) sparks.push({ x: e.clientX, y: e.clientY, vx: rnd(-1, 1), vy: rnd(-1, 1), life: .7, fade: .03, c: pick() });
    hot = e.pointerType === 'mouse' ? e.target.closest?.('button, a, [data-testid="stFileUploaderDropzone"]') : null;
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
    held = performance.now();
    if (e.target.closest?.('.st-key-go_send, .st-key-go_get')) intro = 45;  // warp jump between Send and Receive
    burst(e.clientX, e.clientY, 34, 6);
    rings.push({ x: e.clientX, y: e.clientY, life: 1, c: pick() });
  };
  const over = e => { drag = 1; mouse.x = e.clientX; mouse.y = e.clientY; };
  const drop = () => { drag = 0; burst(mouse.x, mouse.y, 90, 9); };
  const out = e => { if (!e.relatedTarget) { drag = 0; leave(); } };
  const sway = e => {
    if (e.gamma !== null) tilt = { x: Math.max(-.5, Math.min(.5, e.gamma / 60)), y: Math.max(-.5, Math.min(.5, (e.beta - 45) / 60)) };
  };
  const leave = () => { mouse.x = mouse.y = -999; held = 0; hot = null; untilt(); };
  const up = e => {
    if (held && performance.now() - held > 600) supernova(e.clientX, e.clientY);
    held = 0;
    if (e.pointerType === 'touch') leave();
  };

  // fireworks once for each new QR ticket or received file
  const seen = new Set();
  const watch = new MutationObserver(() => {
    const img = document.querySelector('.ticket img');
    const ready = [...document.querySelectorAll('[data-testid="stAlertContentSuccess"]')].map(a => a.textContent);
    [img?.src, ...ready].filter(Boolean).forEach(k => { if (!seen.has(k)) { seen.add(k); fireworks(); } });
  });

  const events = [[window, 'resize', resize], [document, 'pointermove', move], [document, 'pointerdown', down],
    [document, 'pointerup', up], [window, 'deviceorientation', sway], [window, 'dragover', over], [window, 'drop', drop], [window, 'dragleave', out], [document, 'pointercancel', leave], [document.documentElement, 'pointerleave', leave]];
  events.forEach(([t, n, f]) => t.addEventListener(n, f, { passive: true }));
  window.qrfx = { stop() {
    cancelAnimationFrame(raf); watch.disconnect(); untilt(); cv.remove();
    events.forEach(([t, n, f]) => t.removeEventListener(n, f));
    delete window.qrfx;
  } };
  watch.observe(document.body, { childList: true, subtree: true });
  resize(); tick();
})();

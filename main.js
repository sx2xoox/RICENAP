{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => (x = clamp(x), x * x * (3 - 2 * x)), span = (a, b, x) => ease((x - a) / (b - a));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
root.classList.add(calm ? 'no-anim' : 'js');

/* 이미지 묶음: 먼저 듬성듬성 받고 사이를 채워서, 다 받기 전에도 스크롤이 움직인다 */
function strip(dir, n, onload) {
  const im = Array(n), order = [], ok = i => im[i] && im[i].ready;
  for (const st of [n - 1, 24, 12, 6, 3, 2, 1]) for (let i = 0; i < n; i += st) if (!order.includes(i)) order.push(i);
  let next = 0, done = 0;
  const pull = () => {
    if (next >= n) return;
    const i = order[next++], g = im[i] = new Image();
    const end = good => { g.ready = good; done++; onload(done, n, i); pull(); };
    g.onload = () => (g.decode ? g.decode() : Promise.resolve()).then(() => end(true), () => end(true));
    g.onerror = () => end(false);
    g.src = `${dir}/${String(i).padStart(3, '0')}.webp`;
  };
  return {
    start() { for (let k = 0; k < 8; k++) pull(); },
    near(i) { for (let d = 0; d < n; d++) { if (ok(i - d)) return im[i - d]; if (ok(i + d)) return im[i + d]; } },
    get: i => ok(i) ? im[i] : null,
  };
}
function fit(cv, max) {
  const s = Math.min(max, Math.round(cv.clientWidth * Math.min(devicePixelRatio || 1, 2))) || max;
  if (cv.width !== s) cv.width = cv.height = s;
}
const small = Math.min(innerWidth, innerHeight) < 600;

/* 1. 재료 → 캐릭터 */
const LAST = 99, END_T = .97, beats = [];
for (let i = 0; i <= LAST; i++) { beats.push(i); if ((i >= 14 && i < 30) || (i >= 41 && i < 70)) beats.push(i + .5); } // 빠른 구간은 촘촘하게
const stage = $('.stage'), make = $('.make'), cv = $('#scene'), cx = cv.getContext('2d');
const wl = $('.w.l'), wr = $('.w.r'), yolk = $('.yolk'), poster = $('.stage .poster'), caps = $$('.cap'), say = $('.say'), lead = $('.lead'), hint = $('.hint'), zs = $('.stage .zs'), load = $('.load'), nav = $('.nav');
const nap = new Image(); nap.src = 'assets/stills/sleep.webp';
let blink = 0, cur = -1, drawn = -1, dirty = true, mx = 0, my = 0, px = 0, py = 0;
const film = strip(`assets/scene/${small ? 'm' : 'd'}`, beats.length, (d, n) => {
  dirty = true;
  load.textContent = d < n ? `밥 짓는 중 ${Math.round(d / n * 100)}%` : '';
});
function draw(f) {
  /* 다 만들어지면 가끔 눈을 감는다 */
  const now = performance.now(), shut = f > LAST - .4 && nap.naturalWidth && now % 4200 > 3950;
  if (shut !== blink) { blink = shut; dirty = true; }
  let i = 0; while (i < beats.length - 1 && beats[i + 1] - f < f - beats[i]) i++;
  if (!dirty && i === drawn) return;
  const g = film.near(i), w = cv.width;
  if (!g) return;
  cx.clearRect(0, 0, w, w); cx.drawImage(shut ? nap : g, 0, 0, w, w);
  drawn = i; dirty = false;
}
function layout(p) {
  const f = clamp((p - .015) / .875) * LAST, t = f / LAST * END_T, wide = innerWidth > innerHeight && innerWidth > 820;
  draw(f);
  const out = span(.02, .17, t), W = innerWidth, H = innerHeight;
  if (wide) {
    wl.style.transform = `translate(${-out * 46}vw,-50%)`; wr.style.transform = `translate(${out * 46}vw,-50%)`;
  } else {
    wl.style.transform = `translate(${-out * 80}vw,0)`; wr.style.transform = `translate(${out * 80}vw,0)`;
  }
  /* 문구가 있는 쪽 반대로 그림을 살짝 비켜 준다 */
  const shift = wide ? ((1 - span(.02, .12, t)) + span(.06, .15, t) - 2 * span(.32, .40, t) + 2 * span(.535, .60, t) - span(.72, .82, t)) * 9 : 0;
  px += (mx - px) * .06; py += (my - py) * .06;
  cv.style.transform = `translate(calc(${shift}vw + ${px}px),${py}px)`;
  for (const c of caps) {
    const a = +c.dataset.in, b = +c.dataset.out, o = span(a, a + .035, t) * (1 - span(b - .03, b, t)), dy = (1 - span(a, a + .05, t)) * 40 - span(b - .03, b, t) * 40;
    c.style.opacity = o; c.style.visibility = o > .01 ? 'visible' : 'hidden';
    c.style.transform = `translateY(calc(${wide ? '-50%' : '0px'} + ${dy}px))`;
  }
  /* 계란이 머리에 닿는 순간 노른자색이 번진다 */
  const r = cv.getBoundingClientRect(), top = stage.getBoundingClientRect().top, grow = span(.665, .80, t);
  yolk.style.clipPath = `circle(${grow * Math.hypot(W, H) * 1.05}px at ${r.left + r.width * .47}px ${r.top - top + r.height * .25}px)`;
  const fin = span(.86, .955, t);
  poster.style.opacity = fin; poster.style.transform = `translateY(${(1 - fin) * 12}vh)`;
  const s = clamp((p - .915) / .03); say.style.opacity = s; say.style.transform = `scale(${.6 + .4 * s})`;
  const first = 1 - span(.0, .05, t);
  lead.style.opacity = first; hint.style.opacity = first; zs.style.opacity = 1 - span(.03, .09, t);
}

/* 4. 돌려 보기 */
const SPIN = 24, tc = $('#turn'), tx = tc.getContext('2d'), deg = $('#deg'), tags = $$('.tag');
let ang = 0, vel = 0, held = false, spun = false, lastA = NaN, tdirty = true;
const turn = strip('assets/spin', SPIN, () => { tdirty = true; });
function drawTurn() {
  if (lastA === ang && !tdirty) return;
  const a = ((ang % 360) + 360) % 360, i = Math.round(a / 360 * SPIN) % SPIN, g = turn.near(i), w = tc.width;
  if (!g) return;
  tx.clearRect(0, 0, w, w); tx.drawImage(g, 0, 0, w, w);
  for (const q of tags) { const lo = +q.dataset.from, hi = +q.dataset.to, v = lo < 0 && a > 180 ? a - 360 : a; q.classList.toggle('on', v >= lo && v <= hi); }
  if (document.activeElement !== deg || held) deg.value = Math.round(a);
  lastA = ang; tdirty = false;
}
{
  const el = $('.turn'); let x = 0;
  el.addEventListener('pointerdown', e => { held = spun = true; x = e.clientX; vel = 0; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => { if (!held) return; const d = (e.clientX - x) * -.55; x = e.clientX; ang += d; vel = d; });
  for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, () => { held = false; });
  deg.addEventListener('input', () => { spun = true; vel = 0; ang = +deg.value; });
}

/* 5. 김 벗기기 */
{ const w = $('#wipe'), c = $('.cmp'), set = () => c.style.setProperty('--p', w.value + '%'); w.addEventListener('input', set); set(); }

/* 6. 건드리면 깬다 */
{
  const b = $('.poke'); let id;
  b.addEventListener('click', () => { b.classList.add('on'); clearTimeout(id); id = setTimeout(() => b.classList.remove('on'), 1500); });
}

/* 2. 한 단어씩 */
const big = $('.big'); let words = [];
if (!calm) { const t = big.textContent; big.textContent = ''; t.split(' ').forEach((s, i) => { if (i) big.append(' '); const e = document.createElement('span'); e.textContent = s; big.append(e); words.push(e); }); }

/* 화면 갱신 */
const darkSecs = $$('.story, .gim, footer');
let then = 0;
function tick(now) {
  const dt = Math.min(50, now - then || 16); then = now;
  if (!calm) {
    const r = make.getBoundingClientRect(), p = clamp(-r.top / (r.height - innerHeight));
    cur = cur < 0 ? p : Math.abs(p - cur) < .0002 ? p : cur + (p - cur) * (1 - Math.exp(-dt / 95));
    if (r.bottom > -50) layout(cur);
    const br = big.getBoundingClientRect(), q = clamp((innerHeight * .86 - br.top) / (br.height + innerHeight * .25));
    words.forEach((e, i) => e.classList.toggle('on', i < q * (words.length + .5)));
  }
  const tr = tc.getBoundingClientRect();
  if (tr.bottom > 0 && tr.top < innerHeight) {
    if (!held) {
      if (Math.abs(vel) > .02) { ang += vel; vel *= Math.pow(.94, dt / 16); }
      else if (!spun && !calm) ang += dt * .018;
    }
    drawTurn();
  }
  nav.classList.toggle('dark', darkSecs.some(s => { const b = s.getBoundingClientRect(); return b.top < 40 && b.bottom > 40 && b.left < 60; }));
  requestAnimationFrame(tick);
}
const size = () => { fit(cv, small ? 720 : 1200); fit(tc, small ? 720 : 1000); dirty = tdirty = true; };
addEventListener('resize', size); size();
if (matchMedia('(hover:hover)').matches && !calm) addEventListener('pointermove', e => { mx = (e.clientX / innerWidth - .5) * -16; my = (e.clientY / innerHeight - .5) * -10; });
if (!calm) film.start();
new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { turn.start(); o.disconnect(); } }, { rootMargin: '150% 0px' }).observe($('.spin'));
requestAnimationFrame(tick);
}

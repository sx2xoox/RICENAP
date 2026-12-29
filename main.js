{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => (x = clamp(x), x * x * (3 - 2 * x)), span = (a, b, x) => ease((x - a) / (b - a));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
root.classList.add(calm ? 'no-anim' : 'js');

const small = Math.min(innerWidth, innerHeight) < 600, saver = !!navigator.connection?.saveData;
/* 이미지 묶음: 먼저 듬성듬성 받아서 바로 움직이게 하고, 그다음은 지금 보는 곳에서 가까운 장부터 채운다.
   reach를 주면(휴대폰) 보는 곳 앞뒤로 그만큼만 받는다. 안 내려간 장면은 데이터를 쓰지 않는다 */
function strip(dir, n, { step, reach = n, loop = false, onload, coarse }) {
  const im = Array(n), first = [0], ok = i => im[i] && im[i].ready;
  for (let i = step; i < n; i += step) first.push(i);
  if (!loop && first.at(-1) !== n - 1) first.push(n - 1);
  let live = 0, base = 0, last = -1, at = 0, on = false, near = loop ? reach : 5; // 움직이기 전에는 코앞만 받는다
  const next = () => {
    const i = first.find(i => !im[i]); if (i !== undefined) return i;
    for (let d = 0; d <= near && d < n; d++) for (const s of [d, -d]) { const k = loop ? (at + s + n) % n : at + s; if (k >= 0 && k < n && !im[k]) return k; }
  };
  const pull = () => {
    while (on && live < 6) {
      const i = next(); if (i === undefined) return;
      const g = im[i] = new Image(); live++;
      const end = good => { g.ready = good; live--; if (first.includes(i)) { base++; if (base === first.length && coarse) coarse(); } onload(base / first.length); pull(); };
      g.onload = () => end(true);
      g.onerror = () => end(false);
      if (!i) g.fetchPriority = 'high';
      g.src = `${dir}/${String(i).padStart(3, '0')}.webp`;
    }
  };
  return {
    start() { on = true; pull(); },
    near(i) { for (let d = 0; d < n; d++) { if (ok(i - d)) return im[i - d]; if (ok(i + d)) return im[i + d]; } },
    get: i => ok(i) ? im[i] : null,
    settled: () => base === first.length,
    /* 곧 쓸 몇 장만 미리 풀어 둔다. 전부 풀면 휴대폰 메모리가 모자랄 수 있다 */
    seek(i) { if (i === last) return; if (i) near = reach; last = at = i; pull(); for (const d of [0, 1, -1, 2, -2, 3]) { const k = loop ? (i + d + n) % n : i + d; if (ok(k) && im[k].decode) im[k].decode().catch(() => {}); } },
  };
}
function fit(cv, max) {
  const s = Math.min(max, Math.round(cv.clientWidth * Math.min(devicePixelRatio || 1, 2))) || max;
  if (cv.width !== s) cv.width = cv.height = s;
}

/* 두 장 사이를 이어 그리기: 픽셀이 움직인 방향(assets/flow, tools/scene/flow.py)을 따라 앞뒤 장을 밀어서 겹친다.
   WebGL이 없거나 파일로 바로 열면(브라우저가 막는다) 가까운 한 장을 그대로 그린다 */
const VS = 'attribute vec2 p;varying vec2 u;void main(){u=vec2(p.x+1.,1.-p.y)*.5;gl_Position=vec4(p,0,1);}';
const FS = `precision highp float;varying vec2 u;uniform sampler2D A,B,M;uniform vec2 g,o;uniform float t,s;
vec2 mv(vec2 q,float k){q=(clamp(q,.5/s,1.-.5/s)+vec2(o.x*2.+k,o.y))/g;vec3 c=texture2D(M,q).rgb;return (c.rg*255.-128.)/127.*c.b*.25;}
vec4 at(sampler2D T,vec2 q){vec2 i=step(vec2(0.),q)*step(q,vec2(1.));return texture2D(T,q)*i.x*i.y;}
void main(){if(t<=0.){gl_FragColor=at(A,u);return;}
vec2 a=u-t*mv(u,0.);a=u-t*mv(a,0.);vec2 b=u-(1.-t)*mv(u,1.);b=u-(1.-t)*mv(b,1.);
// 갔다가 돌아왔을 때 제자리가 아니면 그 장에는 가려진 곳이다. 그쪽은 덜 섞어서 잔상을 줄인다
vec2 f=mv(a,0.),h=mv(b,1.);float x=(1.-t)*exp(-60.*length(f+mv(a+f,1.)))+1e-4*(1.-t),y=t*exp(-60.*length(h+mv(b+h,0.)))+1e-4*t;
gl_FragColor=mix(at(A,a),at(B,b),smoothstep(.1,.9,y/(x+y)));}`;
const TILE = small ? 64 : 96;
function painter(cv, name) {
  const gl = location.protocol !== 'file:' && cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false });
  if (!gl) {
    const c = cv.getContext('2d');
    return { ready: () => false, flow() {}, draw(a) { c.clearRect(0, 0, cv.width, cv.height); c.drawImage(a, 0, 0, cv.width, cv.height); } };
  }
  const flow = new Image(); let L, pool, map;
  const tex = (unit, img, pre) => {
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pre);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); return t;
  };
  const init = () => {
    const pr = gl.createProgram();
    for (const [k, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const h = gl.createShader(k); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(pr, h); }
    gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    L = {}; for (const n of ['A', 'B', 'M', 'g', 'o', 't', 's']) L[n] = gl.getUniformLocation(pr, n);
    gl.uniform1i(L.A, 0); gl.uniform1i(L.B, 1); gl.uniform1i(L.M, 2); gl.uniform1f(L.s, TILE);
    pool = new Map(); map = null; setFlow();
  };
  const setFlow = () => { if (!flow.naturalWidth || gl.isContextLost()) return; map = tex(2, flow, false); gl.uniform2f(L.g, flow.naturalWidth / TILE, flow.naturalHeight / TILE); };
  const bind = (unit, img) => {   // 최근에 쓴 네 장만 그래픽 메모리에 둔다
    let t = pool.get(img);
    if (t) { pool.delete(img); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); }
    else { t = tex(unit, img, true); if (pool.size > 3) { const [k, old] = pool.entries().next().value; gl.deleteTexture(old); pool.delete(k); } }
    pool.set(img, t);
  };
  init(); flow.onload = () => { setFlow(); dirty = tdirty = true; };
  cv.addEventListener('webglcontextlost', e => e.preventDefault()); cv.addEventListener('webglcontextrestored', init);
  return {
    ready: () => !!map,
    flow() { if (!flow.src) flow.src = `assets/flow/${name}${small ? '-m' : ''}.webp`; },
    /* a에서 b로 t만큼 간 모습. pair는 flow 그림 안의 순서 */
    draw(a, b, t = 0, pair = 0) {
      if (gl.isContextLost()) return;
      const go = b && map && t > 0; gl.viewport(0, 0, cv.width, cv.height); bind(0, a); if (go) bind(1, b);
      gl.uniform1f(L.t, go ? t : 0); gl.uniform2f(L.o, pair % 12, Math.floor(pair / 12)); gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
  };
}
let dirty = true, tdirty = true;

/* 1. 재료 → 캐릭터 */
const LAST = 99, END_T = .97, beats = [];
for (let i = 0; i <= LAST; i++) { beats.push(i); if ((i >= 14 && i < 30) || (i >= 41 && i < 70) || [13, 73, 85].includes(i)) beats.push(i + .5); }
for (const [a, b] of [[15.75, 23.25], [48.75, 50.25], [56.75, 57.25], [58.75, 59.25], [60.25, 61.75]]) for (let f = a; f <= b; f += .5) beats.push(f); // 빠른 구간은 더 촘촘하게
beats.sort((a, b) => a - b);
const stage = $('.stage'), make = $('.make'), cv = $('#scene'), pen = painter(cv, 'scene'), steam = $('.steam'); let warm = -1;
const wl = $('.w.l'), wr = $('.w.r'), yolk = $('.yolk'), poster = $('.stage .poster'), caps = $$('.cap'), say = $('.say'), lead = $('.lead'), hint = $('.hint'), zs = $('.stage .zs'), load = $('.load'), nav = $('.nav');
const nap = new Image();
let poked = 0, whole = false, blink = 0, cur = -1, drawn = -1, mx = 0, my = 0, px = 0, py = 0;
const film = strip(`assets/scene/${small ? 'm' : 'd'}`, beats.length, {
  step: 11, reach: small || saver ? 16 : undefined,
  onload(d) { dirty = true; load.textContent = d < 1 ? `밥 짓는 중 ${Math.round(d * 100)}%` : ''; },
});
function draw(f) {
  /* 다 만들어지면 가끔 눈을 감는다 */
  const now = performance.now(), shut = f > LAST - .4 && nap.naturalWidth && now % 4200 > 3950;
  if (shut !== blink) { blink = shut; dirty = true; }
  if (f > .3 && film.settled()) pen.flow();
  if (f > 60 && !nap.src) nap.src = 'assets/stills/sleep.webp';
  let i = 0; while (i < beats.length - 2 && beats[i + 1] <= f) i++;
  const pos = i + clamp((f - beats[i]) / (beats[i + 1] - beats[i]));
  if (!dirty && Math.abs(pos - drawn) < .004) return;
  film.seek(i);
  const a = film.get(i), b = film.get(i + 1);
  if (shut) pen.draw(nap);
  else if (a && b && pen.ready()) pen.draw(a, b, pos - i, i);
  else { const g = film.near(Math.round(pos)); if (!g) return; pen.draw(g); }
  drawn = pos; dirty = false;
}
/* 스크롤 → 장면. 얼굴이 아직 비어 있는 구간(76~92)은 빨리 지나간다 */
const PACE = [[0, 0], [.80, .76], [.885, .92], [1, 1]];
const along = (x, a, b) => { let i = 1; while (i < PACE.length - 1 && x > PACE[i][a]) i++; const p = PACE[i - 1], q = PACE[i]; return p[b] + (q[b] - p[b]) * clamp((x - p[a]) / (q[a] - p[a])); };
const toFrame = p => along(clamp((p - .015) / .875), 0, 1) * LAST, toScroll = f => f >= LAST ? .96 : along(f / LAST, 1, 0) * .875 + .015;
function layout(p) {
  const f = toFrame(p), t = f / LAST * END_T, wide = innerWidth > innerHeight && innerWidth > 820;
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
  const age = (performance.now() - poked) / 1000, j = poked && age < 1.2 ? Math.exp(-age * 4.5) * Math.sin(age * 24) * .07 : 0;
  cv.style.transform = steam.style.transform = `translate(calc(${shift}vw + ${px}px),${py}px) scale(${1 + j * .6},${1 - j})`;
  /* 갓 지은 밥에서만 김이 난다. 뭉쳐지면 사라진다 */
  const hot = 1 - span(.12, .26, t); if (hot !== warm) { steam.style.opacity = warm = hot; steam.style.visibility = hot ? 'visible' : 'hidden'; }
  whole = f > LAST - 1; cv.classList.toggle('pokable', whole);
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
  steps.classList.toggle('off', t < .04);
  for (const b of stepBtns) b.style.setProperty('--v', clamp((f - b.dataset.from) / (b.dataset.to - b.dataset.from)));
  lead.style.opacity = first; hint.style.opacity = first; zs.style.opacity = 1 - span(.03, .09, t);
}

/* 완성된 캐릭터를 누르면 말랑거리고 밥알이 튄다 */
const lines = ['…5분만 더', '간지러워', '이불 덮는 중', '진짜 5분만']; let pokes = 0;
cv.addEventListener('click', e => {
  const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .55;
  if (!whole || Math.hypot(x / .36, y / .42) > 1) return;
  poked = performance.now(); say.textContent = lines[++pokes % lines.length];
  for (let i = 0; i < 14; i++) {
    const g = document.createElement('i'), a = -Math.PI * (.1 + .8 * Math.random()), d = 90 + 150 * Math.random(), dx = Math.cos(a) * d, dy = Math.sin(a) * d, w = Math.random() * 360;
    g.className = 'grain'; g.style.left = e.clientX + 'px'; g.style.top = e.clientY - stage.getBoundingClientRect().top + 'px'; stage.append(g);
    g.animate([{ transform: `translate(0,0) rotate(${w}deg)` }, { transform: `translate(${dx}px,${dy}px) rotate(${w + 200}deg)`, easing: 'ease-in', offset: .4 }, { transform: `translate(${dx * 1.5}px,${dy + 320}px) rotate(${w + 480}deg)`, opacity: 0 }], { duration: 900 + 400 * Math.random(), easing: 'ease-out' }).onfinish = () => g.remove();
  }
});
const steps = $('.steps'), stepBtns = $$('.steps button');
for (const b of stepBtns) b.addEventListener('click', () => scrollTo({ top: make.offsetTop + toScroll(+b.dataset.to) * (make.offsetHeight - innerHeight), behavior: 'smooth' }));

/* 4. 돌려 보기 */
const SPIN = 48, tc = $('#turn'), tpen = painter(tc, 'spin'), deg = $('#deg'), tags = $$('.tag');
const views = $$('.views button');
let glide = 45, ang = 0, goal = 0, vel = 0, moved = 0, held = false, spun = false, lastA = NaN;
const turn = strip(`assets/spin/${small ? 'm' : 'd'}`, SPIN, { step: 6, loop: true, reach: saver ? 6 : undefined, onload() { tdirty = true; }, coarse: () => tpen.flow() });
function drawTurn() {
  if (lastA === ang && !tdirty) return;
  const a = ((ang % 360) + 360) % 360, pos = a / 360 * SPIN, i = Math.floor(pos) % SPIN, p = turn.get(i), q = turn.get((i + 1) % SPIN);
  turn.seek(i);
  if (p && q && tpen.ready()) tpen.draw(p, q, pos - Math.floor(pos), i);
  else { const g = turn.near(Math.round(pos) % SPIN); if (!g) return; tpen.draw(g); }
  for (const q of tags) { const lo = +q.dataset.from, hi = +q.dataset.to, v = lo < 0 && a > 180 ? a - 360 : a; q.classList.toggle('on', v >= lo && v <= hi); }
  if (document.activeElement !== deg || held) deg.value = a;
  for (const b of views) b.classList.toggle('on', Math.abs((a - b.dataset.deg + 540) % 360 - 180) < 12);
  lastA = ang; tdirty = false;
}
{
  const el = $('.turn'); let x = 0;
  el.addEventListener('pointerdown', e => { held = spun = true; x = e.clientX; vel = moved = 0; goal = ang; glide = 45; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => { if (!held) return; const d = (e.clientX - x) * -.55; x = e.clientX; goal += d; moved += d; });
  for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, () => { held = false; });
  for (const b of views) b.addEventListener('click', () => { spun = true; vel = 0; glide = 220; goal = +b.dataset.deg + 360 * Math.round((ang - b.dataset.deg) / 360); });
  deg.addEventListener('input', () => { spun = true; glide = 45; vel = 0; goal = +deg.value + 360 * Math.round((ang - deg.value) / 360); });
}

/* 5. 김 벗기기: 손을 따라 부드럽게 쫓아간다 */
const wipe = $('#wipe'), cmp = $('.cmp'); let wp = +wipe.value, wd = NaN;
let hintAt = 0, touched = calm;
for (const n of ['pointerdown', 'keydown']) wipe.addEventListener(n, () => { touched = true; });
new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { hintAt = performance.now(); o.disconnect(); } }, { threshold: .7 }).observe(cmp);
function drawWipe(dt) {
  /* 처음 보일 때 한 번, 밀 수 있다는 걸 움직여서 보여 준다 */
  if (hintAt && !touched) { const s = (performance.now() - hintAt - 300) / 2200; if (s > 0) wipe.value = 58 + Math.sin(clamp(s) * Math.PI * 2) * 26 * (1 - clamp(s) * .3); if (s >= 1) { wipe.value = 58; touched = true; } }
  const to = +wipe.value; wp = calm || Math.abs(to - wp) < .02 ? to : wp + (to - wp) * (1 - Math.exp(-dt / 70));
  if (wp !== wd) { cmp.style.setProperty('--p', wp + '%'); wd = wp; }
}

/* 6. 건드리면 깬다 */
{
  const b = $('.poke'); let id;
  b.addEventListener('click', () => { b.classList.add('on'); clearTimeout(id); id = setTimeout(() => b.classList.remove('on'), 1500); });
}

/* 2. 한 단어씩 */
const big = $('.big'); let words = [];
if (!calm) { const t = big.textContent; big.textContent = ''; t.split(' ').forEach((s, i) => { if (i) big.append(' '); const e = document.createElement('span'); e.textContent = s; big.append(e); words.push(e); }); }

/* 화면 갱신 */
/* 메뉴: 첫 장면에서는 늘 보인다. 그 아래에서는 내려갈 때 숨고, 올라갈 때 구역 색 띠와 함께 나와서 제목과 겹치지 않는다 */
const bands = [['.make', 'yolk'], ['.still', 'cream'], ['.story', 'nori'], ['.parts', 'nori'], ['.spin', 'cream'], ['.peel', 'blush'], ['.combo', 'yolk'], ['.lounge', 'nori'], ['.bye', 'dusk'], ['footer', 'nori']].map(([s, c]) => [$(s), c]);
let lastY = scrollY, away = false;
function drawNav() {
  const y = scrollY, m = make.getBoundingClientRect(), pinned = y <= 0 || (m.height && m.bottom >= innerHeight - 1);
  if (pinned) { away = false; lastY = y; }
  else if (Math.abs(y - lastY) > 6) { away = y > lastY; lastY = y; }
  const at = bands.find(([s]) => { const b = s.getBoundingClientRect(); return b.height && b.top <= 34 && b.bottom > 34; });
  nav.classList.toggle('away', away); nav.classList.toggle('solid', !pinned);
  if (at) nav.dataset.band = at[1];
}
let then = 0;
function tick(now) {
  const dt = Math.max(1, Math.min(50, now - then || 16)); then = now;
  if (!calm) {
    const r = make.getBoundingClientRect(), p = clamp(-r.top / (r.height - innerHeight));
    cur = cur < 0 ? p : Math.abs(p - cur) < .0002 ? p : cur + (p - cur) * (1 - Math.exp(-dt / 95));
    if (r.bottom > -50) layout(cur);
    const br = big.getBoundingClientRect(), q = clamp((innerHeight * .86 - br.top) / (br.height + innerHeight * .1));
    words.forEach((e, i) => e.classList.toggle('on', i < q * (words.length + .5)));
  }
  const tr = tc.getBoundingClientRect();
  if (tr.bottom > 0 && tr.top < innerHeight) {
    /* vel은 1ms에 도는 각도. 화면 주사율이 달라도 같은 빠르기로 돈다 */
    if (held) { vel += (moved / dt - vel) * (1 - Math.exp(-dt / 50)); vel = clamp(vel, -.4, .4); moved = 0; }
    else if (Math.abs(vel) > .001) { goal += vel * dt; vel *= Math.exp(-dt / 320); }
    else if (!spun && !calm) goal += dt * .018;
    ang = calm || Math.abs(goal - ang) < .01 ? goal : ang + (goal - ang) * (1 - Math.exp(-dt / glide));
    drawTurn();
  }
  drawWipe(dt);
  drawNav();
  requestAnimationFrame(tick);
}
const size = () => { fit(cv, small ? 720 : 1200); fit(tc, small ? 720 : 1000); dirty = tdirty = true; };
addEventListener('resize', size); size();
if (matchMedia('(hover:hover)').matches && !calm) addEventListener('pointermove', e => { mx = (e.clientX / innerWidth - .5) * -16; my = (e.clientY / innerHeight - .5) * -10; });
if (!calm) film.start();
new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { turn.start(); o.disconnect(); } }, { rootMargin: '60% 0px' }).observe($('.spin'));
requestAnimationFrame(tick);
}

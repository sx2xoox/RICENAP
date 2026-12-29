{
/* 오픈 전 미리보기. 여기 있는 글과 숫자는 모두 예시이고, 방문자가 쓴 글은 이 브라우저에만 남는다.
   실제로 열 때는 load/save 두 함수와 COUNT를 서버(Supabase)로 바꾸면 된다 */
const COUNT = { work: 128, home: 342 };
const REACT = [['good', '수고했다'], ['eat', '밥 먹어라'], ['gim', '김 덮어줌']], VIP = ['egg', '계란 얹어줌'];
const SAMPLE = [
  { id: 's1', t: '회의가 끝났는데 회의록 쓰는 회의가 생김.', w: '23:41', r: { good: 31, eat: 8, gim: 12 } },
  { id: 's2', t: '막차 1분 남기고 탔다.\n오늘 제일 잘한 일임.', w: '23:18', r: { good: 54, eat: 3, gim: 9 }, no: '#007' },
  { id: 's3', t: '저녁을 11시에 먹으면 야식이야 저녁이야?', w: '22:56', r: { good: 6, eat: 47, gim: 5 } },
];
const KEY = 'ricenap-lounge', box = document.querySelector('.lounge'), $ = s => box.querySelector(s), log = $('#log'), qr = $('#qr');
const load = () => { try { const d = JSON.parse(localStorage.getItem(KEY)); return d && typeof d === 'object' ? d : {}; } catch { return {}; } };
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(my)); } catch {} };
const my = Object.assign({ logs: [], on: {}, me: '', qr: false, draft: '' }, load());
if (!Array.isArray(my.logs)) my.logs = [];
if (!my.on || typeof my.on !== 'object') my.on = {};
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

function slip(l, mine, fresh) {
  const no = mine ? (my.qr ? '#001' : '') : l.no, li = el('li', 'slip' + (no ? ' vip' : '') + (fresh ? ' new' : '')), head = el('div', 'head');
  head.append(el('b', '', no ? `삼김이 ${no}` : '지나가던 삼김이')); if (no) head.append(el('em', '', '정품'));
  head.append(el('span', '', mine ? `${l.w} 나` : `${l.w} 예시`));
  const bar = el('div', 'react');
  for (const [k, name] of my.qr ? [...REACT, VIP] : REACT) {
    const key = l.id + k, b = el('button', k === VIP[0] ? 'only' : '', name), n = (l.r?.[k] || 0) + (my.on[key] ? 1 : 0);
    b.type = 'button'; b.dataset.k = key; b.setAttribute('aria-pressed', !!my.on[key]); if (n) b.append(' ', el('b', '', n)); bar.append(b);
  }
  li.append(head, el('p', '', l.t), bar);
  if (mine) { const x = el('button', 'del', '지우기'); x.type = 'button'; x.dataset.del = l.id; head.append(x); }
  return li;
}
function draw(fresh) {
  const focus = document.activeElement?.dataset?.k;
  $('.logs').replaceChildren(...my.logs.map(l => slip(l, true, l.id === fresh)), ...SAMPLE.map(l => slip(l)));
  if (focus) $(`[data-k="${focus}"]`)?.focus({ preventScroll: true });
  for (const k of ['work', 'home']) { $(`#n-${k}`).textContent = `${(COUNT[k] + (my.me === k ? 1 : 0)).toLocaleString('ko')}명`; $(`[data-me=${k}]`).setAttribute('aria-pressed', my.me === k); }
  qr.checked = my.qr; box.classList.toggle('qr', my.qr); $('.left').textContent = `${log.value.length}/60`;
}
$('.write').addEventListener('submit', e => {
  e.preventDefault(); const t = log.value.trim().split(/\n+/).slice(0, 2).join('\n'); if (!t) { log.focus(); return; }
  const id = 'm' + Date.now(), d = new Date();
  my.logs = [{ id, t, w: `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}` }, ...my.logs].slice(0, 5);
  log.value = my.draft = ''; save(); draw(id);
});
log.addEventListener('input', () => { my.draft = log.value; save(); $('.left').textContent = `${log.value.length}/60`; });
log.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) $('.write').requestSubmit(); });
$('.logs').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.del) my.logs = my.logs.filter(l => l.id !== b.dataset.del); else my.on[b.dataset.k] = !my.on[b.dataset.k];
  save(); draw();
});
for (const b of box.querySelectorAll('[data-me]')) b.addEventListener('click', () => { my.me = my.me === b.dataset.me ? '' : b.dataset.me; save(); draw(); });
qr.addEventListener('change', () => { my.qr = qr.checked; save(); draw(); });
log.value = String(my.draft || '').slice(0, 60); draw();
}

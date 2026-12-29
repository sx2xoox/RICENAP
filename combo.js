{
/* 파츠 목록: on이 true면 출시 확정, 아니면 예정. id는 assets/combo의 파일 이름과 같다 */
const PARTS = {
  rice: ['밥', [['white', '흰쌀밥', true, '#f6efdf'], ['kimchi', '김치볶음밥', false, '#e0693a'], ['egg', '계란볶음밥', false, '#f0c552']]],
  gim: ['김', [['classic', '클래식 김', true, '#2c3022'], ['sesame', '참깨 구운김', false, '#5d5a2c'], ['spicy', '매운 불김', false, '#8c2a1c']]],
  top: ['토핑', [['egg', '계란후라이', true, '#f6bf3f'], ['spam', '네모 스팸', false, '#ee9a8d'], ['cheese', '체다 치즈', false, '#f59a23'], ['danmuji', '단무지', false, '#f2dc3a']]],
};
const box = document.querySelector('.combo'), $ = s => box.querySelector(s), form = $('.parts3'), doll = $('.doll');
const KEY = 'ricenap-votes', now = { rice: 'white', gim: 'classic', top: 'egg' };
let votes = [];
try { votes = JSON.parse(localStorage.getItem(KEY)) || []; } catch {}
const find = (k, id) => PARTS[k][1].find(p => p[0] === id), valid = c => Object.keys(PARTS).every(k => find(k, c.split('.')[Object.keys(PARTS).indexOf(k)]));
votes = Array.isArray(votes) ? votes.filter(c => typeof c === 'string' && valid(c)) : [];
const code = () => Object.values(now).join('.'), names = c => Object.keys(PARTS).map((k, i) => find(k, c.split('.')[i])[1]);

form.innerHTML = Object.entries(PARTS).map(([k, [title, list]]) => `<fieldset><legend>${title}</legend>${list.map(([id, name, on, c]) =>
  `<label><input type="radio" name="${k}" value="${id}"${now[k] === id ? ' checked' : ''}><span><i style="background:${c}"></i>${name}${on ? '' : '<small>예정</small>'}</span></label>`).join('')}</fieldset>`).join('');

/* 그림은 다 받은 다음에 바꿔 끼워서 빈 화면이 보이지 않는다 */
let turn = 0;
async function dress() {
  const me = ++turn, want = [['.body', `assets/combo/${now.rice}-${now.gim}.webp`], ['.top', `assets/combo/top-${now.top}.webp`]];
  await Promise.all(want.map(([, src]) => { const g = new Image(); g.src = src; return g.decode().catch(() => {}); }));
  if (me !== turn) return;
  for (const [s, src] of want) $(s).src = src;
  doll.classList.remove('hop'); void doll.offsetWidth; doll.classList.add('hop');
}
function show() {
  const later = Object.keys(PARTS).filter(k => !find(k, now[k])[2]).length, voted = votes.includes(code());
  $('.result').textContent = later ? `${names(code()).join(' + ')}. 예정 파츠 ${later}개 들어감. 아직은 못 데려가.` : `${names(code()).join(' + ')}. 이건 확정. 제일 먼저 나와.`;
  $('.stamp').textContent = later ? '출시 예정' : '출시 확정'; $('.stamp').classList.toggle('later', !!later);
  $('.vote').setAttribute('aria-pressed', voted); $('.vote').textContent = voted ? '한 표 넣음' : '이 조합에 한 표';
  $('.mine').replaceChildren(...votes.map(c => {
    const li = document.createElement('li'), b = document.createElement('button');
    b.type = 'button'; b.textContent = names(c).join(' · '); b.addEventListener('click', () => pick(c.split('.'))); li.append(b); return li;
  }));
}
function pick(ids) {
  Object.keys(PARTS).forEach((k, i) => { now[k] = ids[i]; form.elements[k].value = ids[i]; });
  show(); dress();
}
form.addEventListener('change', () => { for (const k in PARTS) now[k] = form.elements[k].value; show(); dress(); });
form.addEventListener('submit', e => e.preventDefault());
$('.mix').addEventListener('click', () => {
  const old = code(); let ids;
  do ids = Object.values(PARTS).map(([, l]) => l[Math.floor(Math.random() * l.length)][0]); while (ids.join('.') === old);
  pick(ids);
});
$('.vote').addEventListener('click', () => {
  const c = code(); votes = votes.includes(c) ? votes.filter(v => v !== c) : [c, ...votes];
  try { localStorage.setItem(KEY, JSON.stringify(votes)); } catch {}
  show(); if (votes.includes(c)) { doll.classList.remove('hop'); void doll.offsetWidth; doll.classList.add('hop'); }
});
show();
}

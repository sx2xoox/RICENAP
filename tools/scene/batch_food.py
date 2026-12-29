"""음식 구간(인형 털이 다 자라기 전, 92번 앞)만 다시 뽑는다: python batch_food.py <몇 번째 일꾼> <일꾼 수>"""
from main import *
from beats import QUARTERS
me,n=int(sys.argv[1]),int(sys.argv[2]); out=os.path.abspath('final'); os.makedirs(out,exist_ok=True); S.cycles.max_bounces=5; S.cycles.diffuse_bounces=2
F=[f for f in sorted([*range(100)]+[i+.5 for i in [*range(14,30),*range(41,70),13,73,85]]+QUARTERS) if f<92]
order=[]   # 듬성듬성 먼저: 중간에 멈춰도 전체 흐름을 볼 수 있다
for st in (24,8,4,2,1): order+=[f for f in F[::st] if f not in order]
for f in order[me::n]:
    p=f'{out}/f{int(f):03d}'+{0:'',.25:'d',.5:'h',.75:'q'}[f%1]+'.png'
    if os.path.exists(p): continue
    t0=time.time(); frame(.97*f/99); render(p+'.tmp.png',1000,8); os.replace(p+'.tmp.png',p); print('##',f,round(time.time()-t0,1),flush=True)
print('DONE',flush=True)

import sys; import os; res,spp=1000,int(os.environ.get('SPP','16'))
from main import *
out=os.path.abspath('final'); os.makedirs(out,exist_ok=True)
N=100; ids=[]; T0=time.time(); LIM=float(os.environ.get('LIM','1e9'))
for st in (99,33,11,4,2,1):
    for i in range(0,N,st):
        if i not in ids: ids.append(i)
jobs=[('f%03d'%i,.97*i/(N-1),None) for i in ids]
from beats import QUARTERS,quarter
HALF=list(range(41,70))+list(range(14,30))+[13,73,85]   # 빠르게 움직이는 구간은 사이 장면을 하나씩 더
jobs+=[('f%03dh'%i,.97*(i+.5)/(N-1),None) for i in HALF[::2]+HALF[1::2]]
jobs+=[('f'+quarter(f),.97*f/(N-1),None) for f in QUARTERS]
if len(sys.argv)>1: jobs=[j for j in jobs if j[0] in sys.argv[1:]]
else: jobs=jobs+[('r%02d'%k,1.0,k*7.5) for k in range(48)]
for n,t,az in jobs:
    p=f'{out}/{n}.png'
    if os.path.exists(p): continue
    if time.time()-T0>LIM: break
    t0=time.time(); frame(t,az); render(p+'.tmp.png',800 if az is not None else res,spp); os.replace(p+'.tmp.png',p); print('##',n,round(time.time()-t0,1),flush=True)

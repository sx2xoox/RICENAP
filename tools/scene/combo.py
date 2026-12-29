"""조합기 그림: python combo.py  → final/c-<밥>-<김>.png 9장, final/c-top-<토핑>.png 4장
토핑은 몸에 가려지는 부분만 뚫어서 따로 뽑으므로 어떤 몸 위에도 겹칠 수 있다."""
import main
from main import *
out=os.path.abspath('final'); os.makedirs(out,exist_ok=True); want=sys.argv[1:]; RES=int(os.environ.get('RES','800'))
S.render.use_persistent_data=True; frame(1.0,0.)
sm=lambda e,w: ss(.0,1.,np.clip(e/w,0,1))
def recol(F,c): F.c.attributes['col'].data.foreach_set('color',np.c_[c,np.ones(F.n)].astype('f').ravel()); F.c.update_tag()
g=np.random.default_rng(5)
def blobs(P,n,box,rx,ry,seed,ax=(0,2)):
    """몸 표면에 뿌린 타원 무늬. 0~1 세기와 각 점이 속한 무늬 번호"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed); lo,hi=np.array(box,float); C=lo+(hi-lo)*r.random((n,3)); an=r.random(n)*PI; d,i=cKDTree(C).query(P,k=3); w=np.zeros(len(P)); who=np.zeros(len(P),int)
    for q in range(3):
        j=i[:,q]; D=P-C[j]; u=D[:,ax[0]]*np.cos(an[j])+D[:,ax[1]]*np.sin(an[j]); v=-D[:,ax[0]]*np.sin(an[j])+D[:,ax[1]]*np.cos(an[j]); o=np.delete(D,ax,1)[:,0]; h=((u/rx)**2+(v/ry)**2+(o/max(rx,.12))**2<1); who=np.where(h&(w==0),j,who); w=np.maximum(w,h)
    return w,who
base_face,base_suit,base_hem,base_lim=facF.col.copy(),suitF.col.copy(),hemF.col.copy(),[l.col.copy() for l in limF]
lin=lambda *c: np.array(c,float)
def set_rice(k):
    lum=base_face.mean(1,keepdims=True)/base_face.mean(); blush=np.clip((base_face[:,0]/np.maximum(base_face[:,1],1e-3)-1.15)/.6,0,1)[:,None]
    if k=='white': f,l,bc=base_face,[1.,1.,1.],(.95,.875,.735)
    else:
        c=lin(.86,.30,.085) if k=='kimchi' else lin(.93,.66,.16); f=c*lum*(.92+.16*g.random((len(lum),1))); P=facF.ph; box=((-1.2,-2,1.2),(1.2,-.6,3.))
        for n,col,rx,ry,sd in (((60,(.62,.055,.025),.085,.045,3),(55,(.20,.38,.05),.045,.03,4)) if k=='kimchi' else ((60,(.98,.80,.22),.10,.06,5),(48,(.22,.42,.06),.045,.03,6),(34,(.90,.30,.06),.05,.045,7))):
            w,_=blobs(P,n,box,rx,ry,sd); f=np.where(w[:,None]>0,lin(*col)*(.9+.2*g.random((len(P),1))),f)
        f=lerp(f,lin(.86,.20,.13),blush*.75); l=c/lin(.93,.835,.70); bc=tuple(c*1.02)
    recol(facF,np.clip(f,0,1)); [recol(q,np.clip(b*np.array(l),0,1)) for q,b in zip(limF,base_lim)]
    rmix[0][1].inputs[6].default_value=tuple(bc)+(1,); cb.inputs['Base Color'].default_value=tuple(np.array(bc)*.9)+(1,); lb.inputs['Base Color'].default_value=tuple(np.clip(CREAM*.9*np.array(l),0,1))+(1,); skb.inputs['Base Color'].default_value=tuple(np.array(bc)*.97)+(1,)
def set_gim(k):
    s,h=base_suit,base_hem; fc=(.019,.019,.011)
    if k=='sesame':
        s=s*lin(1.5,1.35,.95); w,j=blobs(suitF.ph,1500,((-1.9,-1.6,0),(1.9,1.6,3.9)),.062,.034,9); t=(.85+.3*np.random.default_rng(1).random(1500))[j][:,None]; s=np.where(w[:,None]>0,lin(.80,.62,.34)*t,s); fc=(.028,.025,.011)
    if k=='spicy':
        s=s*lin(3.1,.62,.62); h=h*lin(4.2,.62,.62); w,j=blobs(suitF.ph,900,((-1.9,-1.6,0),(1.9,1.6,3.9)),.05,.036,11); s=np.where(w[:,None]>0,lin(.62,.075,.022)*(.7+.6*np.random.default_rng(2).random(900))[j][:,None],s); fc=(.055,.010,.006)
    recol(suitF,np.clip(s,0,1)); recol(hemF,np.clip(h,0,1)); fab.inputs[7].default_value=fc+(1,); fb.inputs['Base Color'].default_value=fc+(1,)
# ---------- 토핑: 봉제 인형처럼 도톰한 모양 ----------
sp=lambda v,e: np.sign(v)*np.abs(v)**e
qn,qv=160,80; qt=np.linspace(0,2*PI,qn,endpoint=False); qp=np.linspace(0,PI,qv); QT,QP=np.meshgrid(qt,qp,indexing='ij'); QF=grid(qn,qv,True)
def block(a,b,h,e1,e2,sag=0.,wave=0.):
    x=a*sp(np.sin(QP),e1)*sp(np.cos(QT),e2)*(1+wave*np.cos(QT*22)); y=b*sp(np.sin(QP),e1)*sp(np.sin(QT),e2)*(1+wave*np.cos(QT*22)); z=h*sp(np.cos(QP),e1); z=z-sag*(np.hypot(x,y))**2.2
    return np.stack([x,y,z],-1).reshape(-1,3)
def place(V,n,spin,p): return V@frame_from(n,spin).T+np.array(p)
N1=np.array([-.43,-.44,.79]); TOPS={}
def top(k,V,col,n,spin,p,fz=.030):
    W=place(V,n,spin,p); m_,_,b_=mat('t_'+k); setin(b_,Base_Color=tuple(col)+(1,),Roughness=.9); ob=mkmesh('t_'+k,W,QF,m_)
    def cf(P,gg):
        L=(P-np.array(p))@frame_from(n,spin); c=lin(*col)*(.93+.12*gg.random(len(P)))[:,None]
        if k=='spam': w,j=blobs(L,420,((-1,-1,-.6),(1,1,.6)),.035,.028,21,(0,1)); c=np.where(w[:,None]>0,lin(.95,.62,.52)*(.9+.2*gg.random(len(P)))[:,None],c)
        if k=='danmuji': r=np.hypot(L[:,0],L[:,1]); c=np.where((r>.78)[:,None],lin(.90,.62,.03)*(.93+.12*gg.random(len(P)))[:,None],c)
        return c
    F=Fuzz('ft_'+k,110000,W,QF,fz,.0045,fmat,colfn=cf,comb=(.3,0,-.6),lean=1.,seed=30); N=vnorm(W,QF); N=N if (N*(W-W.mean(0))).sum()>0 else -N; F.update(W,1,N=N); TOPS[k]=(ob,F.ob)
top('spam',block(.92,.60,.27,.26,.24),(.86,.34,.27),N1,.42,(-.66,-.60,3.68))
top('cheese',block(1.02,1.02,.085,.35,.14,sag=.34),(.96,.46,.035),nz(np.array([-.24,-.38,.89])),.62,(-.30,-.36,3.84),.020)
top('danmuji',block(.86,.86,.13,.32,1.,wave=.022),(.95,.76,.06),N1,.2,(-.66,-.60,3.60),.022)
TOPS['egg']=(egg,yk,yolF.ob)
def tops(k):
    for q,obs in TOPS.items():
        for o in obs: o.hide_render=q!=k
body_obs=[o for o in S.objects if o.type in('MESH','CURVES') and o not in sum(map(list,TOPS.values()),[]) and o is not gp]
jobs=[(r,k) for r in('white','kimchi','egg') for k in('classic','sesame','spicy')]
def go(n):
    p=f'{out}/{n}.png'
    if (want and n not in want) or (not want and os.path.exists(p)): return
    t0=time.time(); render(p+'.tmp.png',RES,16); os.replace(p+'.tmp.png',p); print('##',n,round(time.time()-t0,1),flush=True)
tops(None)
for r,k in jobs:
    n=f'c-{r}-{k}'
    if not want or n in want: set_rice(r); set_gim(k); go(n)
set_rice('white'); set_gim('classic'); gp.hide_render=True
for o in body_obs: o.is_holdout=True
for k in('egg','spam','cheese','danmuji'): tops(k); go('c-top-'+k)

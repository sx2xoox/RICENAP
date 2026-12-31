from rn import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene
def env(q): return max(0.,min(1.,q))
# ============ RICE ============
NG=9000; NL=520
# grain template
def grain(nu=14,nv=11,food=False):
    th=np.linspace(0,PI,nv); ph=np.linspace(0,2*PI,nu,endpoint=False); V=[]
    for p in ph:
        for t in th:
            if food: x=math.cos(t); r=math.sin(t)**1.08; V.append((x*.120,r*math.cos(p)*.053*(1-.12*x),r*math.sin(p)*.048*(1-.12*x))); continue   # 갓 지은 밥알: 짧고 통통하고 끝이 살짝 모인다
            r=math.sin(t)**.62; x=math.cos(t); V.append((x*.108,(r*math.cos(p))*.050*(1-.16*x)+.012*(x*x),r*math.sin(p)*.044*(1-.16*x)))
    return np.array(V),grid(nu,nv,True)
gV,gF=grain(); gVf,_=grain(food=True)
# area-uniform params on T
u=rng.random((60000,2)); ph=u[:,0]*2*PI; s_=u[:,1]
e=1e-3; A=np.linalg.norm(np.cross(body(ph+e,s_,1,0)-body(ph-e,s_,1,0),body(ph,np.clip(s_+e,0,1),1,0)-body(ph,np.clip(s_-e,0,1),1,0)),axis=1)
A2=np.linalg.norm(np.cross(body(ph+e,s_,1,1)-body(ph-e,s_,1,1),body(ph,np.clip(s_+e,0,1),1,1)-body(ph,np.clip(s_-e,0,1),1,1)),axis=1)
A=np.maximum(A,.5*A2); A=np.nan_to_num(A); pick=rng.choice(60000,NG,replace=False,p=A/A.sum())
gphi,gs=ph[pick],np.clip(s_[pick],.004,.996); gdep=rng.random(NG)**1.5*.17
gsize=.88+.24*rng.random(NG)
g_ang=rng.random(NG)*2*PI; g_tilt=rng.normal(size=NG)*.32; g_roll=rng.random(NG)*2*PI
g_noise=nz(rng.normal(size=(NG,3)))
loose=np.zeros(NG,bool); loose[rng.choice(NG,NL,replace=False)]=True
la=(-.2+rng.random(NG)*(2*PI-1.15)); lr=1.62+rng.random(NG)**2.2*.34
Lpos=np.stack([lr*np.cos(la),lr*np.sin(la)*.9,np.full(NG,.05)],1); 
gtone=rng.random(NG)
g3=np.random.default_rng(31)   # 새로 더한 무작위 값은 따로 뽑는다(rng 순서가 바뀌면 완성된 인형 모습이 달라진다)
gfat=np.stack([.90+.24*g3.random(NG),.92+.20*g3.random(NG),.92+.20*g3.random(NG)],1); gbend=g3.normal(size=NG)*.55
lump_k=nz(g3.normal(size=(14,3)))*(2.2+3.2*g3.random(14))[:,None]; lump_p=g3.random(14)*2*PI; g_in=g3.random(NG); g_jit=g3.random((NG,2))   # 밥이 덩어리져 뭉친 굴곡
rm,rnt,rb=mat('rice'); setin(rb,Base_Color=(.92,.865,.735,1),Roughness=.27,Subsurface_Weight=.6,Subsurface_Scale=.09); rb.inputs['Subsurface Radius'].default_value=(1,.92,.78); rb.inputs['Coat Weight'].default_value=.35; rb.inputs['Coat Roughness'].default_value=.18
geo=rnt.nodes.new('ShaderNodeNewGeometry'); rmix=[]
prev=None
for x0 in (-.80,.79):
    vm=rnt.nodes.new('ShaderNodeVectorMath'); vm.operation='MULTIPLY'; rnt.links.new(geo.outputs['Position'],vm.inputs[0]); vm.inputs[1].default_value=(1,0,1); vd=rnt.nodes.new('ShaderNodeVectorMath'); vd.operation='DISTANCE'; rnt.links.new(vm.outputs[0],vd.inputs[0]); vd.inputs[1].default_value=(x0,0,1.93)
    mr=rnt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.02; mr.inputs[2].default_value=.30; mr.inputs[3].default_value=0; mr.inputs[4].default_value=0; rnt.links.new(vd.outputs['Value'],mr.inputs[0])
    mxn=rnt.nodes.new('ShaderNodeMix'); mxn.data_type='RGBA'; mxn.inputs[6].default_value=(.92,.865,.735,1); mxn.inputs[7].default_value=(.95,.46,.40,1); rnt.links.new(mr.outputs[0],mxn.inputs[0])
    if prev is not None: rnt.links.new(prev.outputs[2],mxn.inputs[6])
    prev=mxn; rmix.append((mr,mxn))
rtone=rnt.nodes.new('ShaderNodeAttribute'); rtone.attribute_name='tone'; rtm=rnt.nodes.new('ShaderNodeMix'); rtm.data_type='RGBA'; rtm.blend_type='MULTIPLY'; rnt.links.new(prev.outputs[2],rtm.inputs[6]); rnt.links.new(rtone.outputs['Color'],rtm.inputs[7]); rnt.links.new(rtm.outputs[2],rb.inputs['Base Color'])
ratt=rnt.nodes.new('ShaderNodeAttribute'); ratt.attribute_name='rest'
rn=rnt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value=16; rn.inputs['Detail'].default_value=3; rnt.links.new(ratt.outputs['Vector'],rn.inputs['Vector'])
rbm=rnt.nodes.new('ShaderNodeBump'); rbm.inputs['Distance'].default_value=.02; rbm.inputs['Strength'].default_value=.3; rnt.links.new(rn.outputs[0],rbm.inputs['Height']); rnt.links.new(rbm.outputs[0],rb.inputs['Normal'])
rrg=rnt.nodes.new('ShaderNodeMapRange'); rrg.inputs[1].default_value=.35; rrg.inputs[2].default_value=.65; rnt.links.new(rn.outputs[0],rrg.inputs[0]); rnt.links.new(rrg.outputs[0],rb.inputs['Roughness'])
def rice_look(f):
    """f=0 갓 지은 밥(반투명, 찰기), f=1 인형"""
    c=tuple(lerp(np.array([.88,.85,.77]),np.array([.95,.875,.735]),f))+(1,); rmix[0][1].inputs[6].default_value=c
    rtm.inputs[0].default_value=1-f; rbm.inputs['Strength'].default_value=.16*(1-f)
    rrg.inputs[3].default_value=lerp(.10,.95,f); rrg.inputs[4].default_value=lerp(.27,.95,f)
    rb.inputs['Emission Color'].default_value=(1.,.92,.74,1); rb.inputs['Emission Strength'].default_value=.02*(1-f); rb.inputs['Subsurface Radius'].default_value=(1,lerp(.86,.92,f),lerp(.62,.78,f)); rb.inputs['Coat Weight'].default_value=.7*(1-f); rb.inputs['Coat Roughness'].default_value=.10; rb.inputs['Specular IOR Level'].default_value=.55-.45*f
    rb.inputs['Subsurface Weight'].default_value=lerp(.45,.6,f); rb.inputs['Subsurface Scale'].default_value=lerp(.07,.09,f); rb.inputs['Transmission Weight'].default_value=0
    cb.inputs['Base Color'].default_value=tuple(lerp(np.array([.90,.85,.73]),np.array([.86,.80,.67]),f))+(1,)
RF=(gF[None]+np.arange(NG)[:,None,None]*len(gV)).reshape(-1,4)
rice=mkmesh('rice',np.repeat(gV[None],NG,0).reshape(-1,3),RF,rm)
def cattr(ob,name,v,kind='FLOAT_COLOR'):
    a=ob.data.attributes.new(name,kind,'POINT'); a.data.foreach_set('color' if kind=='FLOAT_COLOR' else 'vector',v.astype('f').ravel())
_t=np.stack([.91+.09*gtone,.90+.10*gtone,.86+.14*gtone],1); cattr(rice,'tone',np.repeat(np.c_[_t,np.ones(NG)],len(gV),0))
cattr(rice,'rest',(gV[None]+g3.random((NG,1,3))*40).reshape(-1,3),'FLOAT_VECTOR')
def rot_axis(v,ax,an): 
    c,s=np.cos(an)[...,None],np.sin(an)[...,None]; return v*c+np.cross(ax,v)*s+ax*(ax*v).sum(-1,keepdims=True)*(1-c)
# core
cph=np.linspace(0,2*PI,72,endpoint=False); css=np.linspace(0,1,60); CP,CS=np.meshgrid(cph,css,indexing='ij')
cm,_,cb=mat('core'); setin(cb,Base_Color=(.86,.80,.67,1),Roughness=.6,Subsurface_Weight=0.)
CFc=grid(72,60,True); core=mkmesh('core',body(CP.ravel(),CS.ravel(),1,0),CFc,cm)
def upd_rice(t,g0,m,sinkm,squash,wr=0.):
    # per-grain formation progress staggered bottom->top
    g=ss(0,1,np.clip(g0*1.45-gs*.45,0,1)); mid=4*g*(1-g)
    p=body(gphi,gs,g,m); n=bodyN(gphi,gs,g,m)
    p=p-n*lerp(gdep+.05+.055*wr,.088+gdep*.26,sinkm)[:,None]
    lp=(np.sin(p@lump_k.T+lump_p)).sum(1)/3.7; p=p+n*(lp*(.105*(1-g)+.030*g)*(1-m)*(1-wr))[:,None]
    # 더미에서는 반쯤을 안쪽으로 넣어 겉의 밥알이 한 알씩 보이게 하고, 바닥 둘레는 흩뜨린다
    p=p-n*(ss(.42,.60,g_in)*.13*(1-.75*g)*(1-m)*(1-wr))[:,None]; low=(1-ss(.05,.30,p[:,2]))*(1-g)*(1-m); p[:,:2]*=(1+(g_jit[:,0]-.72)*.17*low)[:,None]; p[:,2]+=low*g_jit[:,1]*.09
    # breathing cloud while shaping
    lift=mid*(.10+.55*rng2**3); p=p+n*lift[:,None]+g_noise*(mid*.10)[:,None]; p[:,2]+=mid*.12
    spin=mid*2.2*(rng2-.5)
    # tangent frame
    up=np.array([0,0,1.]); t1=nz(np.cross(np.broadcast_to(up,n.shape)+g_noise*.01,n)); t2=np.cross(n,t1)
    a=g_ang+spin; ax=t1*np.cos(a)[:,None]+t2*np.sin(a)[:,None]; tl=g_tilt*(1-.7*max(sinkm,wr))*lerp(2.1-.6*g,1.,max(m,wr)); ax=nz(ax*np.cos(tl)[:,None]+n*np.sin(tl)[:,None])
    # loose grains hop in
    lg=ss(0,1,np.clip(g0*1.7-la/(2*PI)*.6-.1,0,1)); L=loose
    pl=lerp(Lpos,p,lg[:,None]); pl[:,2]+=np.sin(lg*PI)*(.8+.8*rng2); axl=nz(np.stack([np.cos(g_ang),np.sin(g_ang),0*la],1)+lg[:,None]*ax*2.2)
    p=np.where(L[:,None],pl,p); ax=np.where(L[:,None],axl,ax)
    b=nz(np.cross(n,ax)+1e-6); c=np.cross(ax,b); r=g_roll*(1-sinkm); b2=b*np.cos(r)[:,None]+c*np.sin(r)[:,None]; c2=np.cross(ax,b2)
    sz=gsize*(1-.12*sinkm); q=lerp(gfat*1.13,1.,m); bend=gbend*(1-m)
    gv=lerp(gVf,gV,m)
    G=np.stack([gv[None,:,0]*q[:,0:1],gv[None,:,1]*q[:,1:2]+bend[:,None]*gv[None,:,0]**2,gv[None,:,2]*q[:,2:3]],2) if m<1 else np.broadcast_to(gV[None],(NG,)+gV.shape)
    V=p[:,None]+sz[:,None,None]*(G[...,0:1]*ax[:,None]+G[...,1:2]*b2[:,None]+G[...,2:3]*c2[:,None]*(1-.25*sinkm))
    V[...,2]+=np.maximum(0,.004+.07*wr-V[...,2].min(1))[:,None]*(1-wr)*(1-m)   # 바닥에 파묻힌 밥알은 통째로 올려놓는다
    V[...,2]=np.maximum(V[...,2],.004+.07*wr)
    if wr>0: V[...,:2]*=(1-wr*.16*(1-ss(.08,.42,V[...,2])))[...,None]
    setv(rice,squash(V.reshape(-1,3)))
    gc=ss(0,1,np.clip(g0*1.45-CS.ravel()*.45,0,1)); cp=body(CP.ravel(),CS.ravel(),gc,m); cn=bodyN(CP.ravel(),CS.ravel(),gc,m); CV=cp-cn*(.16+.10*sinkm+.17*(1-m)*(1-wr)); setv(core,squash(CV)); return CV
rng2=rng.random(NG)
# ============ GIM ============
NA=201
OVZ=.55*np.cos(np.linspace(PI,0,92))+.45*np.linspace(-1,1,92)
def rows(k):
    z=SH[k][:,2]; inv=lambda q: np.interp(q,z+np.arange(NS)*1e-7,sg)
    lo,hi=FC[1]-FA[1],FC[1]+FA[1]; cz_=OVZ
    slo,shi=inv(lo),inv(hi)
    return np.r_[np.linspace(.004,slo,46)[:-1],inv(FC[1]+FA[1]*cz_),np.linspace(shi,1,50)[1:]]
sT,sP=rows('T'),rows('P'); NB=len(sT); bT=(sT-sT[0])/(sT[-1]-sT[0]); ovc=np.r_[np.zeros(45),np.sqrt(np.clip(1-OVZ**2,0,1)),np.zeros(49)]
ga=np.linspace(-1,1,NA); GA,GB=np.meshgrid(ga,bT,indexing='ij'); GF=grid(NA,NB); UV=np.stack([(GA.ravel()+1)/2,GB.ravel()],1)
gm,gnt,gb=mat('gim'); N_=gnt.nodes; Lk=gnt.links
def node(nt,t,**k):
    n=nt.nodes.new(t); 
    for a,b in k.items(): setattr(n,a,b)
    return n
uvn=node(gnt,'ShaderNodeUVMap'); uvn.uv_map='UV'
def noise(nt,vec,sc,det=6,ro=.6,scale=(1,1,1),dist=0):
    mp=node(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; nt.links.new(vec,mp.inputs[0]); n=node(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=dist; nt.links.new(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0]
n1=noise(gnt,uvn.outputs[0],9,10,.72,dist=.6); n2=noise(gnt,uvn.outputs[0],55,8,.7,(1,.45,1),.8); n3=noise(gnt,uvn.outputs[0],240,3,.6)
def mth(nt,op,a,b):
    n=node(nt,'ShaderNodeMath',operation=op); 
    for i,q in enumerate((a,b)):
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: nt.links.new(q,n.inputs[i])
    return n.outputs[0]
mx=mth(gnt,'ADD',mth(gnt,'MULTIPLY',n1,.5),mth(gnt,'MULTIPLY',n2,.5))
ramp=node(gnt,'ShaderNodeValToRGB'); Lk.new(mx,ramp.inputs[0]); cr=ramp.color_ramp; cr.elements[0].position=.36; cr.elements[0].color=(.0035,.006,.004,1); cr.elements[1].position=.70; cr.elements[1].color=(.045,.088,.030,1); el=cr.elements.new(.53); el.color=(.009,.020,.009,1)
fab=node(gnt,'ShaderNodeMix',data_type='RGBA'); Lk.new(ramp.outputs[0],fab.inputs[6]); fab.inputs[7].default_value=(.019,.019,.011,1); Lk.new(fab.outputs[2],gb.inputs['Base Color'])
bmp=node(gnt,'ShaderNodeBump'); bmp.inputs['Strength'].default_value=.55; bmp.inputs['Distance'].default_value=.03; Lk.new(mth(gnt,'ADD',mx,mth(gnt,'MULTIPLY',n3,.35)),bmp.inputs['Height']); Lk.new(bmp.outputs[0],gb.inputs['Normal'])
gb.inputs['Roughness'].default_value=.42; gb.inputs['Specular IOR Level'].default_value=.55
trl=node(gnt,'ShaderNodeBsdfTranslucent'); trc=node(gnt,'ShaderNodeMix',data_type='RGBA'); trc.inputs[0].default_value=1; trc.blend_type='MULTIPLY'; Lk.new(ramp.outputs[0],trc.inputs[6]); trc.inputs[7].default_value=(2.2,3.2,1.4,1); Lk.new(trc.outputs[2],trl.inputs[0])
# 구운 김: 섬유가 얽힌 결, 얇은 곳은 올리브색으로 비치고, 잔구멍과 거친 가장자리
nf=noise(gnt,uvn.outputs[0],34,10,.80,(1,.5,1),.9); nb=noise(gnt,uvn.outputs[0],3.2,5,.62,dist=1.); nh=noise(gnt,uvn.outputs[0],62,5,.7,(1,.5,1),1.4)
thin=mth(gnt,'ADD',mth(gnt,'MULTIPLY',nf,.5),mth(gnt,'MULTIPLY',nb,.5))
rp=node(gnt,'ShaderNodeValToRGB'); Lk.new(thin,rp.inputs[0]); c_=rp.color_ramp; c_.elements[0].position=.40; c_.elements[0].color=(.0045,.0075,.0035,1); c_.elements[1].position=.62; c_.elements[1].color=(.30,.262,.045,1)
for q_,v_ in ((.455,(.012,.017,.007,1)),(.505,(.045,.050,.012,1)),(.555,(.125,.117,.022,1))): c_.elements.new(q_).color=v_
look=node(gnt,'ShaderNodeMix',data_type='RGBA'); Lk.new(rp.outputs[0],look.inputs[6]); Lk.new(ramp.outputs[0],look.inputs[7]); look.inputs[0].default_value=0
Lk.new(look.outputs[2],fab.inputs[6]); Lk.new(look.outputs[2],trc.inputs[6])
sep=node(gnt,'ShaderNodeSeparateXYZ'); Lk.new(uvn.outputs[0],sep.inputs[0])
tri_=lambda s_: mth(gnt,'SUBTRACT',.5,mth(gnt,'ABSOLUTE',mth(gnt,'SUBTRACT',s_,.5),0))
rag=mth(gnt,'ADD',mth(gnt,'MULTIPLY',mth(gnt,'SUBTRACT',nb,.5),.05),mth(gnt,'MULTIPLY',mth(gnt,'SUBTRACT',nh,.42),.055))
keep=node(gnt,'ShaderNodeValue'); keep.outputs[0].default_value=1.
edgeA=mth(gnt,'GREATER_THAN',mth(gnt,'MINIMUM',tri_(sep.outputs[0]),tri_(sep.outputs[1])),mth(gnt,'MULTIPLY',rag,keep.outputs[0]))
hole=node(gnt,'ShaderNodeMath',operation='LESS_THAN'); Lk.new(mth(gnt,'ADD',mth(gnt,'MULTIPLY',nh,.72),mth(gnt,'MULTIPLY',nb,.28)),hole.inputs[0]); hole.inputs[1].default_value=.655
solid=node(gnt,'ShaderNodeMath',operation='MAXIMUM'); Lk.new(mth(gnt,'MULTIPLY',edgeA,hole.outputs[0]),solid.inputs[0]); solid.inputs[1].default_value=0
rgh=node(gnt,'ShaderNodeMapRange'); Lk.new(nf,rgh.inputs[0]); rgh.inputs[1].default_value=.36; rgh.inputs[2].default_value=.62; Lk.new(rgh.outputs[0],gb.inputs['Roughness'])
bm2=node(gnt,'ShaderNodeBump'); bm2.inputs['Distance'].default_value=.11; nw=noise(gnt,uvn.outputs[0],6,7,.66,(1,.8,1),1.2); Lk.new(mth(gnt,'ADD',mth(gnt,'MULTIPLY',nw,1.5),mth(gnt,'ADD',thin,mth(gnt,'MULTIPLY',nh,.35))),bm2.inputs['Height']); Lk.new(bm2.outputs[0],bmp.inputs['Normal']); Lk.new(bm2.outputs[0],gb.inputs['Coat Normal'])
def nori_look(f,wrap=0.):
    """f=0 구운 김, f=1 인형 옷감. wrap이 커지면 이음매가 벌어져 보이지 않게 가장자리를 메운다"""
    fab.inputs[0].default_value=f; look.inputs[0].default_value=0; bm2.inputs['Strength'].default_value=1.*(1-f)
    rgh.inputs[3].default_value=lerp(.24,.95,f); rgh.inputs[4].default_value=lerp(.66,.95,f); gb.inputs['Specular IOR Level'].default_value=lerp(.55,.05,f)
    bmp.inputs['Strength'].default_value=lerp(.35,.05,f); msh.inputs[0].default_value=.38*(1-f); gb.inputs['Coat Weight'].default_value=.55*(1-f); gb.inputs['Coat Roughness'].default_value=.22; keep.outputs[0].default_value=float(1-ss(.45,1.,wrap)); solid.inputs[1].default_value=1. if max(f,wrap)>.97 else 0.
msh=node(gnt,'ShaderNodeMixShader'); msh.inputs[0].default_value=.35; Lk.new(gb.outputs[0],msh.inputs[1]); Lk.new(trl.outputs[0],msh.inputs[2]); out=[n for n in N_ if n.type=='OUTPUT_MATERIAL'][0]; trn=node(gnt,'ShaderNodeBsdfTransparent'); amx=node(gnt,'ShaderNodeMixShader'); Lk.new(solid.outputs[0],amx.inputs[0]); Lk.new(trn.outputs[0],amx.inputs[1]); Lk.new(msh.outputs[0],amx.inputs[2]); Lk.new(amx.outputs[0],out.inputs[0])
gim=mkmesh('gim',np.zeros((NA*NB,3)),GF,gm,uv=UV); sol=gim.modifiers.new('s','SOLIDIFY'); sol.thickness=.018; sol.offset=-1
sf=lambda x,y,f,p: np.sin(x*f+p)*np.cos(y*f*1.3+p*2)
crk=(sf(GA,GB,5,.3)*.5+sf(GA,GB*1.2,11,1.1)*.3+sf(GA+GB,GB,23,2)*.16+sf(GA-GB*.6,GB+GA,47,.6)*.08)
J=90
def upd_gim(e,aw,m,squash,op=1.):
    sr=lerp(sT,sP,m); W0,H0=3.7,3.55
    z=np.stack([np.interp(sr,sg,(SH['T'][:,2]*(1-m)+SH['P'][:,2]*m))],0)[0]
    out=np.zeros((NA,NB,3)); q=ss(0,1,aw)
    # opening half-angle per row
    w=np.interp(sr,sg,lerp(SH['T'][:,0],SH['P'][:,0],m)); xo=FA[0]*ovc*op
    def fmin(k): ex=2/EXP[k]; wk=np.interp(sr,sg,SH[k][:,0]); return np.arcsin(np.clip(xo/np.maximum(wk,1e-3),0,.999)**(1/ex))
    de=lerp(fmin('T'),fmin('P'),m)
    tj=np.linspace(0,1,J)
    for sd in (1,-1):
        ph=PI-(PI-de)[None,:]*tj[:,None]            # J x NB
        C=body(ph,np.broadcast_to(sr,ph.shape),1,m); n=bodyN(ph,np.broadcast_to(sr,ph.shape),1,m)
        C=C+n*.045; 
        dC=np.diff(C,axis=0); dl=np.linalg.norm(dC[...,:2],axis=2); seg=np.r_[np.zeros((1,NB)),np.cumsum(dl,0)]; Stot=np.maximum(seg[-1],1e-6)
        idx=np.where(ga>=0)[0] if sd==1 else np.where(ga<=0)[0]; aa=np.abs(ga[idx]); fine=np.linspace(0,1,241)
        for k in range(NB):
            Sk=Stot[k]; qk=float(ss(0,.80-.40*bT[k],aw)); Sf=lerp(W0/2,Sk,qk)
            u=seg[:,k]/Sk; X=np.interp(fine,u,C[:,k,0]); Y=np.interp(fine,u,C[:,k,1]); tx,ty=np.diff(X),np.diff(Y)
            ang=np.unwrap(np.arctan2(ty,tx)) if Sk>1e-3 else np.zeros(240); 
            kap=ss(0,1,np.clip(aw*1.55-.55*fine[1:-1],0,1)); an=np.r_[0,np.cumsum(np.diff(ang)*kap)]+ang[0]*1.0
            st=np.hypot(tx,ty); st=lerp(np.full(240,1/240.),st/max(st.sum(),1e-9),qk)*Sf
            px=X[0]+np.r_[0,np.cumsum(np.cos(an)*st)]; py=Y[0]+np.r_[0,np.cumsum(np.sin(an)*st)]
            if aw>=1: px,py=X,Y
            zf=bT[k]*H0+.02; zz=z[k]+(zf-z[k])*(1-qk)*np.clip(aa*1.6,0,1)
            pt=np.stack([np.interp(aa,fine,px),np.interp(aa,fine,py),zz],1)
            if sd==-1: pt[:,0]*=-1
            out[idx,k]=pt
    # crinkle along normal
    V=out.reshape(-1,3); nn=vnorm(V,GF)
    if (nn[:,1]*(V[:,1])).sum()<0: nn=-nn
    seam=np.exp(-((np.abs(GA)-1)/.022)**2)*(ovc[None]<.05)+np.exp(-(GA/.014)**2)*.8
    V=V+nn*(crk.ravel()*lerp(.06,.018,max(aw**2,m))-seam.ravel()*.05*m+m*.03)[:,None]
    if m>0:
        x,y,zz=V[:,0],V[:,1],V[:,2]
        wr=np.sin(x*3.3+1.7*np.sin(zz*2.1)+y)*np.sin(zz*2.9+1.3*np.sin(x*1.9+y*2))*.022+np.sin(x*7+3*np.sin(zz*3.1))*np.sin(zz*5.5+y*4)*.008
        for ax_,az_,r0 in ((1.6,2.0,.75),(-1.6,2.0,.75),(.72,.25,.62),(-.80,.25,.62)):
            dx_,dz_=(x-ax_),(zz-az_); rr_=np.hypot(np.hypot(dx_,dz_),(y-(0 if az_>1 else -1.3))*.8); an_=np.arctan2(dz_,dx_); wr=wr+.017*np.sin(an_*7+ax_*3)*np.exp(-((rr_-.38)/.26)**2)
        ov=np.exp(-((np.sqrt(((x-FC[0])/FA[0])**2+((zz-FC[1])/FA[1])**2)-1.16)/.07)**2)*(y<0); wr=wr-.045*ov
        V=V+nn*(wr*m)[:,None]
    if e<1:
        a,b=GA.ravel(),GB.ravel(); x=a*W0/2; zz=b*H0; y=.16*a*a*W0/2+.12*np.sin(b*3+a*2)+crk.ravel()*.13+.035*np.sin(a*17+b*5)*np.sin(b*13-a*4)
        tl=.30; y,zz=y+zz*math.sin(tl),zz*math.cos(tl)+.02; an=.16; X=np.stack([x*math.cos(an)-y*math.sin(an)-.35,x*math.sin(an)+y*math.cos(an)+1.55,zz],1)
        V=lerp(X,V,e); V[:,2]+=.25*math.sin(e*PI)
    V=squash(V); setv(gim,V); return V

from scene import *
# ============ EGG ============
NT,NV=300,64
et=np.linspace(0,2*PI,NT,endpoint=False); ev=np.linspace(0,1,NV); ET,EV=np.meshgrid(et,ev,indexing='ij'); EF=grid(NT,NV,True)
er=np.random.default_rng(3); irr=sum(er.normal()*.055/(k**.45)*np.cos(k*et+er.random()*6.3) for k in range(2,11))
e2=np.random.default_rng(8); rough=sum(e2.normal()*.020/(k/11)**.75*np.cos(k*et+e2.random()*6.3) for k in range(11,60))   # 바삭하게 튀겨진 가장자리
def eggwhite(f,droop):
    Rr=.93*(1+irr); Rp=.77*(1+.082*np.cos(6*et+.4)+.012*np.cos(2*et+1)); R=lerp(Rr,Rp,f)[:,None]*(1+rough[:,None]*.34*(1-f)*ss(.72,1,np.sin(EV*PI)))
    a=EV*PI; r=np.sin(a/1)**1.0; # 0 top centre ->1 edge ->0 bottom
    top=EV<.5; rr=np.where(top,np.sin(a),np.sin(a)); 
    # real: thin with raised shoulder around yolk; plush: puffy
    c=np.cos(a)
    hr=np.where(top,.035+.085*np.exp(-(rr/.62)**4)+.012*np.sin(9*ET+rr*8)*rr,0)*np.where(top,np.clip(np.abs(c),0,1)**.35,1)
    hp=np.where(top,.05+.20*np.abs(c)**.5*(1+.16*np.cos(6*ET+.4)*rr),-.07*np.abs(c)**.6+.05)
    hr=hr+ss(.78,1.,rr)*(.062+.030*np.sin(ET*7+1)*np.sin(ET*4)+.014*np.sin(ET*31+2*np.sin(ET*9)))*(1-f)
    x,y=R*rr*np.cos(ET),R*rr*np.sin(ET); z=lerp(hr,hp,f)-droop*(rr*R)**2
    return np.stack([x,y,z],-1).reshape(-1,3),rr.ravel(),top.ravel()
YC=np.array([.05,.03])
yn,yv=64,26
yt=np.linspace(0,2*PI,yn,endpoint=False); ys=np.linspace(0,1,yv); YT,YS=np.meshgrid(yt,ys,indexing='ij'); YF=grid(yn,yv,True)
def yolk(f,droop):
    a=YS*PI*.62; R=lerp(.385,.40,f); h=lerp(.25,.33,f); r=R*np.sin(a)**lerp(.85,.95,f); z=np.maximum(h*np.cos(a)+lerp(.085,.17,f),.03)
    x=r*np.cos(YT)+YC[0]; y=r*np.sin(YT)+YC[1]; return np.stack([x,y,z-droop*.06],-1).reshape(-1,3)
wm,wnt,wb=mat('white'); 
E0,rr0,top0=eggwhite(0,0)
wcol=np.ones((len(rr0),4)); edge=ss(.86,1.0,rr0)*(.62+.38*np.sin(ET.ravel()*13+np.sin(ET.ravel()*5)*2)); wcol[:,:3]=lerp(np.array([.80,.785,.735])[None],np.array([.55,.27,.07])[None],(edge*.8)[:,None])
egg=mkmesh('eggw',E0,EF,wm); at=egg.data.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',wcol.astype('f').ravel())
vc=node(wnt,'ShaderNodeVertexColor'); vc.layer_name='c'; wmix=node(wnt,'ShaderNodeMix',data_type='RGBA'); wnt.links.new(vc.outputs[0],wmix.inputs[6]); wmix.inputs[7].default_value=(.60,.597,.59,1); wnt.links.new(wmix.outputs[2],wb.inputs['Base Color'])
restE=E0.copy(); a_=egg.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',restE.astype('f').ravel())
a_=egg.data.attributes.new('rim','FLOAT','POINT'); a_.data.foreach_set('value',np.where(top0,rr0,1.).astype('f'))
wr_=node(wnt,'ShaderNodeAttribute',attribute_name='rest'); wrim=node(wnt,'ShaderNodeAttribute',attribute_name='rim'); wL=wnt.links
wn1=noise(wnt,wr_.outputs['Vector'],4.5,5,.62); wn2=noise(wnt,wr_.outputs['Vector'],26,5,.7)
cris=mth(wnt,'ADD',wrim.outputs['Fac'],mth(wnt,'ADD',mth(wnt,'MULTIPLY',mth(wnt,'SUBTRACT',wn1,.5),.34),mth(wnt,'MULTIPLY',mth(wnt,'SUBTRACT',wn2,.5),.20)))
wrp=node(wnt,'ShaderNodeValToRGB'); wL.new(cris,wrp.inputs[0]); w_=wrp.color_ramp; w_.elements[0].position=.80; w_.elements[0].color=(.90,.89,.845,1); w_.elements[1].position=1.; w_.elements[1].color=(.13,.035,.006,1)
for q_,v_ in ((.865,(.83,.72,.46,1)),(.905,(.66,.34,.075,1)),(.95,(.33,.105,.014,1))): w_.elements.new(q_).color=v_
wL.new(wrp.outputs[0],wmix.inputs[6])
wv=node(wnt,'ShaderNodeTexVoronoi'); wv.inputs['Scale'].default_value=8.5; wL.new(wr_.outputs['Vector'],wv.inputs['Vector']); wbl=node(wnt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); wL.new(wv.outputs['Distance'],wbl.inputs[0]); wbl.inputs[1].default_value=.10; wbl.inputs[2].default_value=.42; wbl.inputs[3].default_value=1; wbl.inputs[4].default_value=0
wgate=node(wnt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); wL.new(cris,wgate.inputs[0]); wgate.inputs[1].default_value=.55; wgate.inputs[2].default_value=.88
wbb=node(wnt,'ShaderNodeBump'); wbb.inputs['Distance'].default_value=.06; wL.new(mth(wnt,'ADD',mth(wnt,'MULTIPLY',wbl.outputs[0],wgate.outputs[0]),mth(wnt,'MULTIPLY',wn2,mth(wnt,'MULTIPLY',wgate.outputs[0],.7))),wbb.inputs['Height'])
setin(wb,Subsurface_Weight=.4,Subsurface_Scale=.08,Roughness=.28); wb.inputs['Subsurface Radius'].default_value=(1,.95,.85); wtc=node(wnt,'ShaderNodeTexCoord'); wn=noise(wnt,wtc.outputs['Object'],7,5,.55); wbm=node(wnt,'ShaderNodeBump'); wbm.inputs['Distance'].default_value=.05; wbm.inputs['Strength'].default_value=.35; wnt.links.new(wn,wbm.inputs['Height']); wL.new(wbb.outputs[0],wbm.inputs['Normal']); wnt.links.new(wbm.outputs[0],wb.inputs['Normal'])
ym,ynt,yb=mat('yolk'); setin(yb,Subsurface_Weight=.35,Subsurface_Scale=.12,Roughness=.12); yb.inputs['Subsurface Radius'].default_value=(1,.55,.2); yb.inputs['Coat Weight'].default_value=.6; yb.inputs['Coat Roughness'].default_value=.06
yk=mkmesh('yolk',yolk(0,0),YF,ym)
def frame_from(n,spin):
    n=np.array(n,float); n/=np.linalg.norm(n); x=np.array([1,0,0.]); x=x-n*x.dot(n); x/=np.linalg.norm(x); y=np.cross(n,x); R=np.stack([x,y,n],1); c,s=math.cos(spin),math.sin(spin); return R@np.array([[c,-s,0],[s,c,0],[0,0,1]])
E1=np.array([-.70,-.62,3.56])
def upd_egg(k,f,m,squash,bn):
    droop=.20*ss(.85,1,k)*(1-.55*f)
    W,_,_=eggwhite(f,droop); Y=yolk(f,droop)
    e_=ss(0,1,k); n1=lerp(np.array([-.30,-.42,.85]),np.array([-.43,-.44,.79]),m); n=nz(lerp(np.array([.0,-.10,1.]),n1,ss(.45,1,k)))
    flip=2*PI*ss(.05,.85,k); pT=np.array([-.18,-.62,3.42]); p=lerp(np.array([1.93,-2.1,.085]),lerp(pT,E1,m),e_); p[2]+=1.75*math.sin(PI*min(1,k*1.02))**1.0*(1 if k<1 else 0); p[1]-=.5*math.sin(PI*k)
    R=frame_from(n,.5-.5*k); ax=np.array([math.cos(.6),math.sin(.6),0]); c,s=math.cos(flip),math.sin(flip); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); Fl=np.eye(3)+s*K+(1-c)*K@K; R=Fl@R
    # squish on landing
    q=np.array([1+.10*bn,1+.10*bn,1-.25*bn])
    fn=lambda V: (V*q)@R.T+p
    W,Y=fn(W),fn(Y)
    if k>=1: W,Y=squash(W),squash(Y)
    setv(egg,W); setv(yk,Y); wmix.inputs[0].default_value=f; wb.inputs['Roughness'].default_value=lerp(.20,.8,f); wbm.inputs['Strength'].default_value=lerp(.16,.22,f); wbb.inputs['Strength'].default_value=.5*(1-f)
    yb.inputs['Base Color'].default_value=tuple(lerp(np.array([.95,.33,.012]),np.array([.86,.55,.08]),f))+(1,); yb.inputs['Roughness'].default_value=lerp(.12,.85,f); yb.inputs['Coat Weight'].default_value=.6*(1-f)
    return W,Y
# ============ LIMBS / HEM ============
CREAM=np.array([.93,.835,.70])
lm,_,lb=mat('limb'); setin(lb,Base_Color=tuple(CREAM*.9)+(1,),Roughness=.9)
sn,sv=48,30; st=np.linspace(0,2*PI,sn,endpoint=False); sp=np.linspace(0,PI,sv); ST,SP=np.meshgrid(st,sp,indexing='ij'); SF=grid(sn,sv,True)
SU=np.stack([np.sin(SP)*np.cos(ST),np.sin(SP)*np.sin(ST),np.cos(SP)],-1).reshape(-1,3)
def capsule(a,b,r0,r1):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; x=nz(np.cross(d,[0,1,0.])); y=np.cross(d,x)
    z=SU[:,2]; h=np.clip((1-z)/2,0,1); ax=np.where(z>0,0,1)*0+ss(.25,.75,h); r=lerp(r0,r1,ax)
    return a+np.outer(ax*L,d)-np.outer(z*r,d)*1.0+np.outer(SU[:,0]*r,x)+np.outer(SU[:,1]*r,y)
def arm(sd,g,wave=0):
    a=np.array([sd*1.56,.02,2.05]); tip=np.array([sd*2.06,-.02,1.66+wave]); return capsule(a,lerp(a+np.array([sd*.01,0,-.01]),tip,g),.19*g+.01,.205*g+.01)
def foot(sd,g):
    c=np.array([-.80 if sd<0 else .72,-1.22+.6*(1-g),.225*g+.02*(1-g)]); V=SU*np.array([.285,.47,.235])*max(g,.02); V[:,2]+=.05*SU[:,1]*-1*g; return V+c
limbs=[mkmesh('l%d'%i,SU,SF,lm) for i in range(4)]
def limbV(g,wave=0): return [arm(-1,g),arm(1,g,wave),foot(-1,g),foot(1,g)]
hn,hv=220,14; ht=np.linspace(0,2*PI,hn,endpoint=False); hp=np.linspace(0,2*PI,hv,endpoint=False); 
i,j=np.meshgrid(np.arange(hn),np.arange(hv),indexing='ij'); i=i.ravel(); j=j.ravel(); HF=np.stack([i*hv+j,i*hv+(j+1)%hv,((i+1)%hn)*hv+(j+1)%hv,((i+1)%hn)*hv+j],1)
def frontpt(x,z,m,off):
    """point on front of body at (x,z)"""
    o=0
    for k,wt in (('T',1-m),('P',m)):
        if wt<=0: continue
        zz=SH[k][:,2]+np.arange(NS)*1e-7; s=np.interp(z,zz,sg); w=np.interp(s,sg,SH[k][:,0]); ex=2/EXP[k]; phi=np.arcsin(np.clip(np.abs(x)/np.maximum(w,1e-3),0,.9999)**(1/ex))*np.sign(x)
        o=o+wt*(shape(k,phi,s)+bodyN(phi,s,1,0 if k=='T' else 1)*np.asarray(off)[...,None])
    return o
def hemV(m,g,op=1.):
    k=1.035; x=FC[0]*m+FA[0]*op*k*np.cos(ht); z=FC[1]+FA[1]*k*np.sin(ht); C=frontpt(x,z,m,np.full(hn,.05)); Tn=nz(np.roll(C,-1,0)-np.roll(C,1,0)); N=nz(C-np.array([0,0,FC[1]])*[1,0,1]*1-np.array([0,0,0])); N=nz(frontpt(x,z,m,np.full(hn,.2))-C); B=np.cross(Tn,N); r=.054*g+.004
    return (C[:,None]+r*(np.cos(hp)[None,:,None]*B[:,None]*1.15+np.sin(hp)[None,:,None]*N[:,None]*1.1)).reshape(-1,3)
fm,_,fb=mat('fab'); setin(fb,Base_Color=(.019,.019,.011,1),Roughness=.9)
hem=mkmesh('hem',hemV(1,1),HF,fm)
bm_,_,bb=mat('snap'); setin(bb,Base_Color=(.008,.008,.009,1),Roughness=.3); snaps=[mkmesh('sn%d'%i,SU,SF,bm_) for i in range(2)]
# ============ FACE DECAL ============
DW,DH=2048,1440; X0,X1,Z0,Z1=-.98,.94,1.50,2.85
def P2(x,z): return ((x-X0)/(X1-X0)*DW,(Z1-z)/(Z1-Z0)*DH)
def face_img(op,mouth,path):
    im=Image.new('RGBA',(DW,DH),(34,24,24,0)); al=Image.new('L',(DW,DH),0); d=ImageDraw.Draw(al); u=DW/(X1-X0); pup=Image.new('L',(DW,DH),0); dp=ImageDraw.Draw(pup)
    for (x0,x1,p0,p1,zt,zb) in ((-.835,-.415,-.675,-.415,2.285,1.99),(.288,.728,.465,.722,2.29,1.995)):
        a=P2(x0,zt); b=P2(x1,zt-.068)
        if op>0:
            h=(zt-.03-zb)*op; q0=P2(p0,zt-.03); q1=P2(p1,zt-.03-h); 
            rad=(q1[0]-q0[0])/2; box=[q0[0],q0[1]-2*rad,q1[0],q1[1]]
            dp.rounded_rectangle(box,radius=min(rad*.98,(box[3]-box[1])/2),fill=255); dp.rectangle([q0[0]-9,0,q1[0]+9,q0[1]],fill=0)
        d.rounded_rectangle([a[0],a[1],b[0],b[1]],radius=.03*u,fill=255)
    al.paste(255,(0,0),pup)
    if mouth>0:
        cx,cz=-.036,2.085; R=.205; xs=np.linspace(-.150*mouth,.150*mouth,60); pts=[P2(cx+x,cz-math.sqrt(R*R-x*x)+.0) for x in xs]; w=int(.036*u); d.line(pts,fill=255,width=w,joint='curve')
        for q in (pts[0],pts[-1]): d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=255)
    A=np.asarray(al).astype(float); pu=np.asarray(pup.filter(ImageFilter.GaussianBlur(1))).astype(float)/255
    yy,xx=np.mgrid[0:DH,0:DW]; thr=.5+.5*np.sin((yy+3*np.sin(xx/37))*2*PI/15)*1; stitch=.5+.5*np.sin(xx*2*PI/19+yy*.35)
    inner=np.asarray(pup.filter(ImageFilter.MinFilter(25))).astype(float)/255
    base=np.array([22,14,14.])[None,None]; col=base*(.75+.5*(inner*thr+(1-inner)*stitch))[...,None]; col+=inner[...,None]*np.array([20,13,14.])*(.4+.6*thr[...,None])
    Image.fromarray(np.dstack([np.clip(col,0,255),A]).astype('uint8'),'RGBA').save(path); return A>100
dgx,dgz=150,110; dx,dz=np.meshgrid(np.linspace(X0,X1,dgx),np.linspace(Z0,Z1,dgz),indexing='ij'); DUV=np.stack([(dx.ravel()-X0)/(X1-X0),(dz.ravel()-Z0)/(Z1-Z0)],1)
dm,dnt,db=mat('face'); ti=node(dnt,'ShaderNodeTexImage'); dnt.links.new(ti.outputs[0],db.inputs['Base Color']); dnt.links.new(ti.outputs[1],db.inputs['Alpha']); setin(db,Roughness=.75); db.inputs['Specular IOR Level'].default_value=.1
dbm=node(dnt,'ShaderNodeBump'); dbm.inputs['Strength'].default_value=.5; dbm.inputs['Distance'].default_value=.02; dnt.links.new(ti.outputs[0],dbm.inputs['Height']); dnt.links.new(dbm.outputs[0],db.inputs['Normal'])
dec=mkmesh('decal',np.zeros((dgx*dgz,3)),grid(dgx,dgz),dm,uv=DUV)
Aful=face_img(float(os.environ.get('EYES','1')),1,'/tmp/face_full.png')   # EYES=0: 눈 감은 얼굴용. 눈동자 자리에도 털을 심는다
def infeat(p,grow=6):
    x=np.clip(((p[:,0]-X0)/(X1-X0)*DW).astype(int),0,DW-1); y=np.clip(((Z1-p[:,2])/(Z1-Z0)*DH).astype(int),0,DH-1); return AfulD[y,x]&(p[:,1]<0)
AfulD=np.asarray(Image.fromarray((Aful*255).astype('uint8')).filter(ImageFilter.MaxFilter(21)))>0

import bpy, numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(7)
PI=math.pi
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)

# ---------- body shapes: profile (w,d,z) by s in 0..1 (bottom->top) ----------
NS=240
def prof(pts):
    p=np.array(pts,float)
    from scipy.interpolate import PchipInterpolator
    seg=np.r_[0,np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,2])))]
    f=PchipInterpolator(seg/seg[-1],p); q=f(np.linspace(0,1,2000))
    seg=np.r_[0,np.cumsum(np.hypot(np.diff(q[:,0]),np.diff(q[:,2])))]; seg/=seg[-1]
    s=np.linspace(0,1,NS)
    return np.stack([np.interp(s,seg,q[:,i]) for i in range(3)],1)
yw=[(588,60,50),(589,100,80),(584,132,102),(575,146,112),(560,158,122),(540,171,135),(520,179,144),(500,184,149),(480,186,151),(460,184,151),(440,180,150),(420,175,148),(400,170,145),(380,164,141),(360,158,136),(340,151,130),(320,143,124),(300,132,116),(280,119,106),(260,103,92),(240,83,75),(225,58,54),(214,33,32),(208,0,0)]
P=prof([(0,0,0.02)]+[(w/100,d/100,(590-y)/100) for y,w,d in yw])
# onigiri: rounded triangle
def tri():
    R=.62; H=3.45; B=1.92
    # inset triangle centre points: bottom corners and apex, offset by R
    import cv2
    A=np.array([[-B+R,R],[B-R,R],[0,H-R]])
    out=[]
    for ang in np.linspace(-PI/2,PI/2,400):
        n=np.array([math.cos(ang),math.sin(ang)]); k=np.argmax(A@n); out.append(A[k]+R*n)
    o=np.array(out); o=np.vstack([[0,0],o]); 
    w=np.maximum(o[:,0],0); z=o[:,1]
    dp=.98*np.minimum(1,np.sqrt(np.clip(w/.75,0,1)*(2-np.clip(w/.75,0,1))))
    return w,dp,z
w,d,z=tri()
def prof2(w,d,z):
    p=np.stack([w,d,z],1); keep=np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-5]; p=p[keep]
    seg=np.r_[0,np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,2])))]; seg/=seg[-1]; s=np.linspace(0,1,NS)
    return np.stack([np.interp(s,seg,p[:,i]) for i in range(3)],1)
T=prof2(w,d,z)
th=np.linspace(0,PI/2,300); mw=1.72*np.cos(th)**.9; mz=1.5*np.sin(th)**1.25
M=prof2(np.r_[0,mw],np.r_[0,mw*.92],np.r_[0,mz])
EXP={'M':2.0,'T':3.6,'P':2.25}
SH={'M':M,'T':T,'P':P}
sg=np.linspace(0,1,NS)
def shape(k,phi,s):
    p=SH[k]; w=np.interp(s,sg,p[:,0]); d=np.interp(s,sg,p[:,1]); z=np.interp(s,sg,p[:,2]); e=2/EXP[k]
    sn,cs=np.sin(phi),np.cos(phi)
    return np.stack([w*np.sign(sn)*np.abs(sn)**e, -d*np.sign(cs)*np.abs(cs)**e, z],-1)
def body(phi,s,g,m):
    """g: mound->triangle, m: triangle->plush"""
    a=shape('T',phi,s)
    if np.any(g<1): a=lerp(shape('M',phi,s),a,np.asarray(g)[...,None] if np.ndim(g) else g)
    if m>0: a=lerp(a,shape('P',phi,s),m)
    return a
def bodyN(phi,s,g,m):
    e=1e-3; s=np.clip(s,2e-3,1-2e-3)
    du=body(phi+e,s,g,m)-body(phi-e,s,g,m); dv=body(phi,s+e,g,m)-body(phi,s-e,g,m)
    return nz(np.cross(du,dv))

# face opening oval (front view x,z)
FC=(-0.02,2.13); FA=(1.05,.76)
# ---------- mesh helpers ----------
def mkmesh(name,V,F,mat,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist() if hasattr(F,'tolist') else F); 
    if uv is not None:
        l=me.uv_layers.new(name='UV'); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',uv[idx].astype('f').ravel())
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.materials.append(mat)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return ob
def setv(ob,V): 
    ob.data.vertices.foreach_set('co',V.astype('f').ravel()); ob.data.update()
def grid(nu,nv,wrap=False):
    F=[];mu=nu if wrap else nu-1
    i,j=np.meshgrid(np.arange(mu),np.arange(nv-1),indexing='ij'); i=i.ravel();j=j.ravel(); i2=(i+1)%nu
    return np.stack([i*nv+j,i2*nv+j,i2*nv+j+1,i*nv+j+1],1)
def vnorm(V,F):
    a=V[F[:,1]]-V[F[:,0]]; b=V[F[:,2]]-V[F[:,0]]; n=np.cross(a,b); N=np.zeros_like(V)
    for k in range(F.shape[1]): np.add.at(N,F[:,k],n)
    return nz(N)
# ---------- materials ----------
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; return m,nt,b
def setin(b,**k):
    for n,v in k.items(): b.inputs[n.replace('_',' ')].default_value=v
class Fuzz:
    """hair strands rooted on a mesh"""
    def __init__(s,name,n,V,F,L,r,mat,keep=None,colfn=None,comb=(0,0,-1),lean=.8,seg=4,seed=1):
        g=np.random.default_rng(seed); T3=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F
        A=np.linalg.norm(np.cross(V[T3[:,1]]-V[T3[:,0]],V[T3[:,2]]-V[T3[:,0]]),axis=1); 
        t=g.choice(len(T3),n,p=A/A.sum()); a,b=g.random(n),g.random(n); k=a+b>1; a[k],b[k]=1-a[k],1-b[k]
        s.t=T3[t]; s.w=np.stack([1-a-b,a,b],1); 
        P0=(V[s.t]*s.w[...,None]).sum(1)
        if keep is not None: q=keep(P0); s.t,s.w,P0=s.t[q],s.w[q],P0[q]
        s.n=len(P0); s.F=F; s.L=L*(.7+.6*g.random(s.n)); s.seg=seg; s.lean=lean
        s.jit=g.normal(size=(s.n,3))*.28; s.comb=np.array(comb,float); s.ph=P0; s.g=g
        s.sw=np.stack([np.sin(P0[:,2]*2.1+P0[:,0]*1.7),np.sin(P0[:,0]*2.3+1),np.cos(P0[:,1]*1.9+P0[:,2])],1)*.55
        c=bpy.data.hair_curves.new(name); c.add_curves([seg]*s.n); s.c=c; s.ob=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(s.ob); c.materials.append(mat)
        rad=np.tile(np.linspace(1,.25,seg),s.n)*r; at=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',rad.astype('f'))
        s.col=(np.ones((s.n,3)) if colfn is None else colfn(P0,g)); at=c.attributes.new('col','FLOAT_COLOR','CURVE'); at.data.foreach_set('color',np.c_[s.col,np.ones(s.n)].astype('f').ravel())
    def update(s,V,grow,N=None,mask=None):
        s.ob.hide_render=grow<=.01
        if grow<=.01: return
        N=vnorm(V,s.F) if N is None else N
        p=(V[s.t]*s.w[...,None]).sum(1); n=nz((N[s.t]*s.w[...,None]).sum(1))
        c=s.comb+s.sw; c=c-(c*n).sum(1,keepdims=True)*n
        L=s.L*grow
        if mask is not None: L=L*mask(p)
        d0=nz(n+s.jit*.8); d1=nz(n*.55+c*s.lean+s.jit)
        k=np.linspace(0,1,s.seg)[None,:,None]; Q=p[:,None]-n[:,None]*.01+L[:,None,None]*(d0[:,None]*(k-.5*k*k)+d1[:,None]*(.62*k*k))
        s.c.attributes['position'].data.foreach_set('vector',Q.astype('f').ravel()); s.c.update_tag()

def fuzzmat(name,rough=.75,spec=.25,sss=0):
    m,nt,b=mat(name); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; nt.links.new(a.outputs['Color'],b.inputs['Base Color']); setin(b,Roughness=rough); b.inputs['Specular IOR Level'].default_value=spec
    return m

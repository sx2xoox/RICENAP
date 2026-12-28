from scene2 import *
import time
Q=float(os.environ.get('HQ','1'))   # hair density
ident=lambda V:V
# --- reference (final) meshes for rooting fuzz
gimP=upd_gim(1,1,1,ident); W1,Y1=upd_egg(1,1,1,ident,0); L1=limbV(1); H1=hemV(1,1)
fmat=fuzzmat('fz',.8,.18); 
def olive(P,g):
    X=P[:,0];Y=P[:,1];Z=P[:,2]; hf=np.sin(X*8+2.2*np.sin(Z*5+Y*3))*np.sin(Z*9+2*np.sin(X*6+Y*4))*.30+np.sin(X*19+3*np.sin(Z*11))*np.sin(Z*21+3*np.sin(X*13+Y*9))*.22
    n=.5+hf+.4*np.sin(P[:,0]*3.1+np.sin(P[:,2]*2.3))*np.sin(P[:,2]*2.7+P[:,1]*2); b=np.array([.086,.083,.049])*np.clip(.50+.25*g.random(len(P))+.62*n,.25,2)[:,None]; return b
def cream(P,g): return CREAM*(.94+.12*g.random(len(P)))[:,None]
def seamkeep(P): return True
suitF=Fuzz('fsuit',int(560000*Q),gimP,GF,.042,.0042,fmat,colfn=olive,comb=(0,0,-1),lean=1.5,seed=2)
hemF=Fuzz('fhem',int(46000*Q),H1,HF,.045,.0045,fmat,colfn=olive,comb=(0,0,-.4),lean=.5,seed=3)
limF=[Fuzz('fl%d'%k,int(30000*Q),L1[k],SF,.024,.0040,fmat,colfn=cream,comb=(0,0,-1),lean=.8,seed=4+k) for k in range(4)]
yolF=Fuzz('fy',int(60000*Q),Y1,YF,.026,.0045,fmat,colfn=lambda P,g: np.array([.90,.60,.10])*(.95+.08*g.random(len(P)))[:,None],comb=(.4,0,-.6),lean=1.,seed=10)
# face fleece on inner body patch
fx,fz=np.meshgrid(np.linspace(-1.12,1.12,130),np.linspace(FC[1]-.84,FC[1]+.84,100),indexing='ij'); FFc=grid(130,100)
def faceV(m): return frontpt(fx.ravel(),fz.ravel(),m,np.full(fx.size,-.10)) 
def bulge(V): 
    r=((V[:,0]-FC[0])/1.12)**2+((V[:,2]-FC[1])/.84)**2; V=V.copy(); V[:,1]-=.0*np.clip(1-r,0,1); return V
FV1=bulge(faceV(1))
def fleece(P,g):
    c=np.array([.94,.865,.73])*(.86+.22*g.random(len(P)))[:,None]
    # pale rice-shaped flecks
    k=700; cx=g.uniform(-1.1,1.1,k); cz=g.uniform(1.3,2.95,k); an=g.random(k)*PI
    from scipy.spatial import cKDTree
    tr=cKDTree(np.c_[cx,cz]); d,i=tr.query(np.c_[P[:,0],P[:,2]],k=5); w=np.zeros(len(P))
    for q in range(5):
        j=i[:,q]; ddx=P[:,0]-cx[j]; ddz=P[:,2]-cz[j]; u=ddx*np.cos(an[j])+ddz*np.sin(an[j]); v=-ddx*np.sin(an[j])+ddz*np.cos(an[j]); w=np.maximum(w,((u/.085)**2+(v/.038)**2<1)*1.)
    c=np.where(w[:,None]>9,np.array([.98,.91,.775])*(.95+.1*g.random(len(P)))[:,None],c)
    global fleck; fleck=w
    for x0 in (-.80,.79):
        r=np.exp(-(((P[:,0]-x0)/.165)**2+((P[:,2]-1.93)/.15)**2)); c=lerp(c,np.array([.93,.42,.36])[None],(.62*r)[:,None])
    return c
facF=Fuzz('ff',int(210000*Q),FV1,FFc,.045,.0036,fmat,colfn=fleece,keep=lambda P:~infeat(P),comb=(0,0,-.5),lean=.9,seed=12)
facF.jit*=1.5
skm,_,skb=mat('skin'); setin(skb,Base_Color=(.92,.845,.71,1),Roughness=.95); skin=mkmesh('skin',FV1,FFc,skm)
# ============ world / light / camera ============
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.film_transparent=True; S.view_settings.view_transform='Standard'; S.view_settings.look='None'
S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=7; S.cycles.diffuse_bounces=4; S.cycles.glossy_bounces=2; S.cycles.transmission_bounces=2; S.cycles.transparent_max_bounces=6; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
S.render.use_persistent_data=False; S.cycles_curves.shape='RIBBONS'
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(1,.965,.915,1); bg.inputs[1].default_value=.66
def area(name,loc,tgt,size,en,col=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=en; l.color=col; o=bpy.data.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
    from mathutils import Vector
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
key=area('key',(-5.5,-5.5,8.5),(0,0,1.5),5.0,880,(1,.96,.90)); fill=area('fill',(6,-6,4),(0,0,1.8),6,130,(1,.98,.95)); rim=area('rim',(4.0,6,6.5),(0,0,2),3,330,(1,.96,.9))
gp=mkmesh('ground',np.array([[-30,-30,0],[30,-30,0],[30,30,0],[-30,30,0]],float),np.array([[0,1,2,3]]),mat('gr')[0]); gp.is_shadow_catcher=True
cam=bpy.data.cameras.new('c'); cam.lens=85; co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); S.camera=co
piv=bpy.data.objects.new('piv',None); bpy.context.collection.objects.link(piv)
for o in (key,fill,rim): o.parent=piv
def camera(az,el,W,tz,tx=0):
    from mathutils import Vector
    D=W*85/36; a=math.radians(az); e=math.radians(el); T_=Vector((tx,0,tz)); p=T_+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*D; co.location=p; co.rotation_euler=(T_-p).to_track_quat('-Z','Y').to_euler()
def bounce(x,a,f): return a*math.exp(-x*5)*math.sin(x*f) if x>0 else 0
# ============ timeline ============
def pose(t):
    k={}
    k['rice']=env((t-.05)/.31)
    k['ge']=float(ss(.30,.41,t)); xa=env((t-.375)/.205); k['aw']=float(lerp(xa,ss(0,1,xa),.55)) 
    k['egg']=env((t-.535)/.145); k['op']=float(ss(.705,.80,t))
    k['m']=float(ss(.715,.84,t)); k['fz']=float(ss(.735,.90,t)); 
    x=env((t-.80)/.12); k['limb']=float(1-(1-x)**3*(1-1.6*x*0)) if x>0 else 0.; k['limb']*=1+.10*math.sin(PI*min(1,x))
    k['eye']=float(ss(.845,.875,t)*0+ss(.905,.955,t)); k['line']=float(ss(.835,.875,t)); k['mouth']=float(ss(.88,.93,t))
    return k
def frame(t,az=None):
    k=pose(t); tl=t-.68
    sq=bounce(tl,.075,46)+ .05*math.sin(PI*env((t-.70)/.05))*0 + (-.045*math.sin(PI*env((t-.72)/.10)))*1.0
    def squash(V):
        if sq==0: return V
        q=V.copy(); q[:,2]*=1-sq; q[:,:2]*=1+sq*.5; return q
    m,fz=k['m'],k['fz']
    CV=upd_rice(t,k['rice'],m,fz,squash,float(ss(.40,.52,t)))
    Gv=upd_gim(k['ge'],k['aw'],m,squash,k['op'])
    W,Y=upd_egg(k['egg'],fz,m,squash,max(0,bounce(tl,1.,46)))
    rmix[0][1].inputs[6].default_value=tuple(lerp(np.array([.92,.865,.735]),np.array([.95,.875,.735]),fz))+(1,); [setattr(q[0].inputs[3],'default_value',.62*fz) for q in rmix]; rb.inputs['Roughness'].default_value=lerp(.27,.95,fz); rb.inputs['Coat Weight'].default_value=.35*(1-fz); rb.inputs['Specular IOR Level'].default_value=.5-.4*fz
    fab.inputs[0].default_value=fz; gb.inputs['Roughness'].default_value=lerp(.42,.95,fz); gb.inputs['Specular IOR Level'].default_value=lerp(.55,.05,fz); bmp.inputs['Strength'].default_value=lerp(.55,.05,fz); msh.inputs[0].default_value=.35*(1-fz)
    GN=vnorm(Gv,GF); GN=GN if (GN*(Gv-np.array([0,0,1.9]))).sum()>0 else -GN; suitF.update(Gv,fz,N=GN); 
    yolF.update(Y,fz)
    lv=limbV(k['limb']) if k['limb']>0 else None
    for i_,o in enumerate(limbs):
        o.hide_render=lv is None
        if lv: V=squash(lv[i_]); setv(o,V); limF[i_].update(V,k['limb'])
        else: limF[i_].ob.hide_render=True
    hem.hide_render=fz<=.02
    if fz>.02: V=squash(hemV(m,fz,k['op'])); setv(hem,V); hemF.update(V,fz)
    else: hemF.ob.hide_render=True
    for i_,o in enumerate(snaps):
        o.hide_render=fz<.3; setv(o,squash(SU*np.array([.095,.05,.095])*fz+np.array([0,[1.485,1.555][i_],[2.27,1.42][i_]])))
    skin.hide_render=facF.ob.hide_render=fz<=.15
    if fz>.15:
        g=float(ss(.15,1,fz)); V=faceV(m); V=lerp(V+np.array([0,.10,0])*(1-g),bulge(V),g); V=squash(V); setv(skin,V); facF.update(V,g)
    dec.hide_render=k['line']<=0
    if k['line']>0:
        face_img(k['eye'],k['mouth'],'/tmp/face_%d.png'%os.getpid()); im=ti.image
        if im: bpy.data.images.remove(im)
        ti.image=bpy.data.images.load('/tmp/face_%d.png'%os.getpid()); 
        V=frontpt(dx.ravel(),dz.ravel(),m,np.full(dx.size,-.012)); V=bulge(V); V[:,1]-=.012; setv(dec,squash(V)); 
    c=float(ss(0,.62,t)); c2=float(ss(.60,.92,t))
    if az is None: az=lerp(-15,9,c); az=lerp(az,0,c2)
    camera(az,lerp(lerp(25,15,c),5.5,c2),lerp(lerp(7.0,6.6,c)+.75*math.exp(-((t-.462)/.06)**2),5.75,c2),lerp(lerp(1.42,2.0,c),2.10,c2),lerp(lerp(.26,.12,c),0,c2)); piv.rotation_euler=(0,0,math.radians(az if t>=1 else 0))
def render(path,res,spp):
    S.render.resolution_x=S.render.resolution_y=res; S.cycles.samples=spp; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    res,spp=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]; os.makedirs(out,exist_ok=True)
    for a in sys.argv[4:]:
        t0=time.time()
        if a.startswith('az'): frame(1.0,float(a[2:])); fn=a
        else: frame(float(a)); fn='t%.4f'%float(a)
        t1=time.time(); render(f'{os.path.abspath(out)}/{fn}.png',res,spp); print('##',a,'setup %.1f render %.1f'%(t1-t0,time.time()-t1),flush=True)

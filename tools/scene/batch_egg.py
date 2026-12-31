"""계란만 바꿨을 때: 이미 뽑은 그림에서 계란 둘레만 다시 뽑아 끼운다: python batch_egg.py [원본 폴더=final] [저장 폴더=eggf] [처음=0] [끝=91]"""
from main import *
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import glob, cv2
S.cycles.max_bounces=5; S.cycles.diffuse_bounces=2; S.render.use_border=True; S.render.use_crop_to_border=False; S.render.resolution_x=S.render.resolution_y=1000
src,dst,fa,fb=(sys.argv[1:]+['final','eggf','0','91'][len(sys.argv)-1:]); fa,fb=float(fa),float(fb); os.makedirs(dst,exist_ok=True); tag={'':0,'d':.25,'h':.5,'q':.75}
for p in sorted(glob.glob(src+'/f*.png')):
    b=os.path.basename(p)[1:-4]; f=int(b[:3])+tag[b[3:]]; o=f'{dst}/f{b}.png'
    if f>=92 or not fa<=f<=fb or os.path.exists(o): continue
    t0=time.time(); frame(.97*f/99); bpy.context.view_layer.update()
    V=np.empty(len(egg.data.vertices)*3); egg.data.vertices.foreach_get('co',V); V=V.reshape(-1,3)[::23]; V=V.mean(0)+(V-V.mean(0))*1.12
    if f<58: V=np.r_[V,V*[1,1,0]]   # 바닥 그림자까지
    q=np.array([world_to_camera_view(S,S.camera,Vector(v))[:2] for v in V]); lo=np.clip(q.min(0)-.07,0,1); hi=np.clip(q.max(0)+.07,0,1)
    S.render.border_min_x,S.render.border_min_y=lo; S.render.border_max_x,S.render.border_max_y=hi
    t=f'{dst}/_egg{fa:g}.png'; render(os.path.abspath(t),1000,8)
    a=np.asarray(Image.open(p).convert('RGBA')).astype(float); c=np.asarray(Image.open(t).convert('RGBA')).astype(float); n=1000
    x0,x1,y0,y1=int(lo[0]*n),int(hi[0]*n),int((1-hi[1])*n),int((1-lo[1])*n); m=np.zeros((n,n),np.float32); m[y0+(12 if y0>4 else 0):y1-(12 if y1<n-4 else 0),x0+(12 if x0>4 else 0):x1-(12 if x1<n-4 else 0)]=1; m=cv2.blur(m,(21,21),borderType=cv2.BORDER_REPLICATE)[...,None]
    al=a[...,3:]*(1-m)+c[...,3:]*m; rgb=(a[...,:3]*a[...,3:]*(1-m)+c[...,:3]*c[...,3:]*m)/np.maximum(al,1e-6)
    Image.fromarray((np.dstack([rgb,al])+.5).clip(0,255).astype('u1'),'RGBA').save(o); os.remove(t); print('##',f,round(time.time()-t0,1),flush=True)
print('DONE',flush=True)

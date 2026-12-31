"""재료 확대 '밥' 컷(final/mrice.png): 밥알을 물리 시뮬레이션으로 떨어뜨려 서로 파고들지 않게 쌓는다. python ricepile.py"""
from main import *
from mathutils import Euler
frame(0.0); R_=np.random.default_rng(5); N=int(os.environ.get('N','460'))
for o in (gim,egg,yk,rice,core): o.hide_render=o.hide_viewport=True
def shape(nu,nv,fat,bend):
    v=[]
    for p in np.linspace(0,2*PI,nu,endpoint=False):
        for t in np.linspace(0,PI,nv):
            x=math.cos(t); r=math.sin(t)**.86; v.append((x*.122,r*math.cos(p)*.051*fat*(1-.13*x)+bend*(x*x-.4),r*math.sin(p)*.046*fat*(1-.13*x)))
    return np.array(v)
W,D=.80,1.02
def wall(loc,size):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,scale=True); bpy.ops.rigidbody.object_add(type='PASSIVE'); o.rigid_body.collision_shape='BOX'; o.rigid_body.friction=.8; o.hide_render=True
bpy.ops.rigidbody.world_add(); w=S.rigidbody_world; w.substeps_per_frame=5; w.solver_iterations=10
Z=6.0
wall((0,0,Z-.25),(4,4,.5)); fl=bpy.context.object; fl.hide_render=False; fl.data.materials.append(cm)   # 틈으로 비치는 바닥도 밥색
for sx in (-1,1): wall((sx*(W+.25),0,Z+3),(.5,4,7)); wall((0,sx*(D+.25),Z+3),(4,.5,7))
tl,tn=16,12; lo=[]; faces=grid(tl,tn,True); K=12
ms=[mkmesh(f'gr{k}',shape(tl,tn,.90+.22*R_.random(),R_.normal()*.007),faces,rm) for k in range(K)]
for m in ms:
    c=np.ones((len(m.data.vertices),4)); 
    a=m.data.color_attributes.new('tone','FLOAT_COLOR','POINT'); c[:,:3]=.94+.06*R_.random(); a.data.foreach_set('color',c.astype('f').ravel())
    a=m.data.attributes.new('rest','FLOAT_VECTOR','POINT'); v=np.empty(len(c)*3,'f'); m.data.vertices.foreach_get('co',v); a.data.foreach_set('vector',v+R_.random()*30); m.hide_render=m.hide_viewport=True
per=34
for i in range(N):
    o=ms[i%K].copy(); o.hide_render=o.hide_viewport=False; bpy.context.collection.objects.link(o); s=.92+.18*R_.random(); o.scale=(s,s,s)
    o.location=((R_.random()*2-1)*(W-.15),(R_.random()*2-1)*(D-.15),Z+.2+(i//per)*.24+R_.random()*.12); o.rotation_euler=Euler((R_.random()*6.28,(R_.random()-.5)*1.4,R_.random()*6.28)); lo.append(o)
for o in bpy.context.selected_objects: o.select_set(False)
for o in lo: o.select_set(True)
bpy.context.view_layer.objects.active=lo[0]; bpy.ops.rigidbody.objects_add(type='ACTIVE')
for o in lo: r=o.rigid_body; r.collision_shape='CONVEX_HULL'; r.friction=.75; r.restitution=0; r.linear_damping=.12; r.angular_damping=.3; r.use_margin=True; r.collision_margin=.001; r.mass=.05
S.frame_start=1; S.frame_end=80; w.point_cache.frame_end=80; t0=time.time()
for f in range(1,81):
    S.frame_set(f)
    if f%20==0: print('## f',f,round(time.time()-t0,1),flush=True)
dg=bpy.context.evaluated_depsgraph_get(); zs=np.array([o.evaluated_get(dg).matrix_world.translation.z for o in lo]); top=float(np.percentile(zs,97)); print('## sim',round(time.time()-t0,1),'top',round(top-Z,2),flush=True)
c=dict(loc=(.1,-1.75,top+3.0),aim=(0,.0,top-.15))
from mathutils import Vector
co.location=Vector(c['loc']); co.rotation_euler=(Vector(c['aim'])-co.location).to_track_quat('-Z','Y').to_euler(); co.data.lens=float(os.environ.get('LENS','104')); co.data.sensor_width=36; co.data.shift_x=co.data.shift_y=0
for l in [o for o in bpy.data.objects if o.type=='LIGHT']: l.hide_render=True
area('rk',(-1.9,1.9,top+2.3),(0,0,top),1.3,float(os.environ.get('KEY','82')),(1,.95,.86)); area('rf',(2.4,-1.2,top+2.6),(0,0,top),2.6,13,(.95,.97,1))
rice_look(0); rb.inputs['Subsurface Weight'].default_value=1.; rb.inputs['Subsurface Scale'].default_value=.035; rb.inputs['Emission Strength'].default_value=0; cb.inputs['Base Color'].default_value=(.72,.64,.50,1)
rmix[0][1].inputs[6].default_value=(.92,.865,.755,1); S.cycles.max_bounces=8; S.cycles.diffuse_bounces=5
rs=float(os.environ.get('RS','1')); S.render.use_border=False; S.render.resolution_x,S.render.resolution_y=int(900*rs),int(1250*rs); S.cycles.samples=int(os.environ.get('SPP','32')); S.render.image_settings.color_mode='RGBA'
S.render.filepath=os.path.abspath(os.environ.get('OUT','final/mrice.png')); bpy.ops.render.render(write_still=True); print('## done',round(time.time()-t0,1),flush=True)

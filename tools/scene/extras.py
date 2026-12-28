import sys, main
from main import *
out=os.path.abspath('final'); want=sys.argv[1:]; sp=int(os.environ.get('SPP','24')); rs=float(os.environ.get('RS','1'))
def shot(n,w,h):
    S.render.resolution_x,S.render.resolution_y=int(w*rs),int(h*rs); S.cycles.samples=sp; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); print('##',n,flush=True)
if 'sleep' in want:
    op=main.pose
    def p2(t): k=op(t); k['eye']=0.; return k
    main.pose=p2; frame(.97); shot('sleep',1000,1000); main.pose=op
frame(0.0)
if 'rice' in want: gim.hide_render=egg.hide_render=yk.hide_render=True; cb.inputs['Base Color'].default_value=(.60,.53,.40,1); camera(-20,62,1.45,1.05,0); shot('mrice',900,1250); gim.hide_render=egg.hide_render=yk.hide_render=False
if 'egg' in want:
    from mathutils import Vector
    rice.hide_render=core.hide_render=gim.hide_render=True; camera(-10,50,2.0,.1,1.98); co.location+=Vector((0,-2.1,0)); shot('megg',900,1250); rice.hide_render=core.hide_render=gim.hide_render=False
if 'gim' in want:
    from mathutils import Vector
    rice.hide_render=core.hide_render=egg.hide_render=yk.hide_render=True; key.data.energy=260; bl=area('back',(.6,5.2,3.6),(-.35,1.9,2.0),2.2,900,(1,.98,.88)); camera(9,-4,1.7,2.0,-.35); co.location+=Vector((0,1.9,0)); shot('mgim',900,1250)

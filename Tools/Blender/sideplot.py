import bpy,sys
from PIL import Image,ImageDraw
fbx,out,ax=sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx)
pts=[]
for o in bpy.context.scene.objects:
  if o.type=='MESH':
    for v in o.data.vertices: pts.append(o.matrix_world@v.co)
a=0 if ax=='x' else 1
S=700;W=800;img=Image.new('RGB',(W,W),'white');d=ImageDraw.Draw(img)
X=lambda u:W/2+u*S; Y=lambda z:W/2-z*S
for g in [i/10 for i in range(-5,6)]:
  d.line([(X(g),0),(X(g),W)],fill=(220,220,220)); d.text((X(g)+2,2),f'{g:.1f}',fill='blue')
  d.line([(0,Y(g)),(W,Y(g))],fill=(220,220,220)); d.text((2,Y(g)),f'{g:.1f}',fill='blue')
for p in pts: d.point((X(p[a]),Y(p[2])),fill='black')
img.save(out)

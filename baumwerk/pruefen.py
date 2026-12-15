import bpy as b, os,sys
from mathutils import Vector
for i in map(int,sys.argv[sys.argv.index('--')+1:]):
 name=['Maple','Wishing Tree','Wisteria'][i]
 b.ops.wm.open_mainfile(filepath=os.path.abspath('baumwerk/entwurf/'+name+'.blend'))
 s=b.context.scene
 for o in s.objects:
  if o.type=='MESH':
   print(name,o.name,len(o.data.polygons));assert len(o.data.polygons)>0 and not o.data.validate()
 s.render.resolution_percentage=34;s.cycles.samples=4
 for j in range(2):
  if j:
   s.camera.location=(6,8,5);s.camera.rotation_euler=(Vector((0,0,1.98))-s.camera.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=os.path.abspath('baumwerk/entwurf/%d%d.png'%(i,j));b.ops.render.render(write_still=True)

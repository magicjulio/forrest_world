import bpy as b,os
for name in ['Maple','Wishing Tree','Wisteria']:
 path=os.path.abspath('Modelle/'+name)
 b.ops.wm.open_mainfile(filepath=path+'.blend')
 for m in b.data.materials:m.use_backface_culling=False
 b.ops.export_scene.gltf(filepath=path+'.glb',export_format='GLB',export_cameras=False,export_lights=False,export_normals=False,export_texcoords=False)

"""bash .baumwerk/run -t 3 -P baumwerk/tatze.py -- Modelle"""
from pathlib import Path
import bpy, sys, json
from math import sin, cos, pi, tau
from mathutils import Vector as V
from mathutils.geometry import interpolate_bezier

X,Y,Z = map(V, [(1,0,0),(0,1,0),(0,0,1)])
def radial(a):
    return X*cos(a)+Y*sin(a)

def loft(label, rows, colors):
    verts,faces,paint = groups.setdefault(label, ([],[],[]))
    n = len(rows[0])
    offset = len(verts)
    if isinstance(colors,str):
        colors = [colors]*len(rows)
    for i,row in enumerate(rows):
        if i:
            for j in range(n):
                a = offset+(i-1)*n+j
                b = offset+(i-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
                paint.append(colors[i-1])
        verts.extend(row)
    faces.extend([tuple(reversed(range(offset,offset+n))),tuple(range(len(verts)-n,len(verts)))])
    paint.extend([colors[0],colors[-1]])

def sweep(label, path, widths, color, ratio=1, axis=X, n=12):
    rows=[]
    for i,p in enumerate(path):
        d=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        if p.z==0: d=Z
        if abs(axis.dot(d))>.99: axis=d.orthogonal()
        v=d.cross(axis).normalized()
        axis=v.cross(d)
        rows.append([p+widths[i]*(axis*cos(j*tau/n)+v*ratio*sin(j*tau/n)) for j in range(n)])
    loft(label,rows,color)

def blue():
    sweep('Stängel',list(map(V,[(-10,0,0),(-11,0,17),(-13,0,45),(-9,0,81),(2,0,120),(9,0,149),(6,0,174),(2,0,196),(3,0,204)])),
        [30,33,30,22,18,19,25,30,22],'58b529',n=24)
    for k,(p,d) in enumerate([(Z*76-X*10,-X*137+Y*22),(Z*49-X*12,X*149-Y*19)]):
        u=d.normalized()
        v=Z.cross(u)*.55+Z*.84
        if k==0: v=Z.cross(u)*.55-Z*.84
        normal=u.cross(v)
        def leaf(t,s):
            return p+d*t+Z*(29*t+31*sin(pi*t))+v*s+normal*abs(s)*.15
        rows=[]
        for i in range(19):
            t=i/18
            w=1+31*sin(pi*t)**.86
            rows.append([leaf(t,w*cos(a*pi/8))+normal*(.12*w*sin(a*pi/8)) for a in range(16)])
        loft('Laub',rows,'21b34a')
        sweep('Blattadern',[leaf(i/18,0)+normal*(.6+3.7*sin(i*pi/18)) for i in range(17)],
              [2.4-i*.115 for i in range(17)],'179039')
        for t in [.27,.48,.65]:
            for side in [-1,1]:
                path=[]
                for j in range(7):
                    q=t+.16*j/6
                    path.append(leaf(q,side*j*3.5)+normal*(.45+3.6*sin(pi*q)*(1-(j/7)**2)**.5))
                sweep('Blattadern',path,[1.25-j*.18 for j in range(7)],'179039',n=7)
    for layer in [0,1]:
        for i in range(6):
            u=radial(tau*i/6+(.09 if layer else .56))
            v=Z.cross(u)
            rows=[]
            for j in range(19):
                t=j/18
                w=4+(66 if layer else 55)*sin(t*pi)**(.5 if layer else .75)
                row=[]
                for a in range(24):
                    s=cos(a*pi/12)
                    r=(133 if layer else 137)*t
                    if not layer: r+=t**6*13*cos(3*pi*s)
                    h=198+layer*11+(22 if layer else 11)*sin(pi*t)-(34 if layer else 35)*t**3-s*s*w*.24
                    row.append(u*r+v*(w*s)+Z*(h+sin(a*pi/12)*(2+.08*w)+t*5*sin(2*i)))
                rows.append(row)
            loft('Blütenblätter' if layer else 'Sternkranz',rows,
                ['056aba']*6+['068edc']*6+['10aff8']*10 if layer else '0575b6')
    for s in [-1,1]:
        for fork in [-1,1]:
            path=[V((s*(99*t+9*fork*t**4),-6+fork*10*t,210+45*t+23*sin(pi*t)+fork*7*t**4)) for t in [j/14 for j in range(15)]]
            sweep('Goldene Fäden',path,[7+2*sin(j*pi/14)-5*(j/14)**8 for j in range(15)],'ff9224',axis=Y)
    path=[]
    for curve in [[(3,0,205),(4,0,274),(27,1,266),(49,2,312)],
                  [(49,2,312),(72,4,363),(6,15,384),(-18,10,343)],
                  [(-18,10,343),(-29,4,325),(-21,-6,309),(-9,-12,292)]]:
        path.extend(interpolate_bezier(*map(V,curve),15)[:-1])
    rows=[]
    for i,p in enumerate(path):
        d=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        t=i/(len(path)-1)
        w=d.cross(Y).normalized()
        u=w*cos(t*pi)+Y*sin(t*pi)
        rows.append([p+u*(8+10*t)*cos(a*pi/8)+d.cross(u)*4*sin(a*pi/8) for a in range(16)])
    loft('Goldene Spirale',rows,'ff8821')

def bear():
    sweep('Spross',[Z*0,Z*18,Z*65,Z*116,Z*164,Z*215,Z*252,Z*284],
        [17,22,18,15,10,5,4,3],'71ac40')
    for k,(x,y,z,rx,ry,rz,tilt,turn,col) in enumerate([
        (41,57,185,75,38,86,.18,-.34,'76c749'),(-91,37,127,68,35,90,-.43,.68,'6ac24c'),
        (106,10,109,66,33,85,.61,-.77,'65bf46'),(-25,-4,144,63,33,76,-.22,.19,'89d754'),
        (50,-56,99,66,39,92,.31,-.42,'7ed452'),(-73,-65,92,79,42,84,-.49,.17,'40b740')]):
        p=V((x,y,z))
        u=radial(turn)
        d=Z*cos(tilt)+u*sin(tilt)
        u=u*cos(tilt)-Z*sin(tilt)
        v=d.cross(u)
        sweep('Spross',[Z*max(15,z-112),p-d*rz*.68,p],[12,16,12],'69b13b')
        rows=[]
        for j in range(21):
            a=pi*(j+.15)/20.3
            rows.append([p-d*rz*cos(a)+(u*rx*cos(b*pi/16)+v*ry*sin(b*pi/16))*sin(a)**.88 for b in range(32)])
        loft('Samtblätter',rows,col)
        for j in range(-2,3):
            a=j*.345
            q=p+u*rx*sin(a)+d*rz*cos(a)
            out=(d*cos(a)+u*sin(a)*.64).normalized()
            sweep('Krallen',[q+out*h-v*b for h,b in [(-15,0),(-6,0),(1,0),(6,1),(10,3),(15,6)]],
                [18,16,12,8,5,.9],[col,'9eba3e','c49034','d66b31','c94422'],.88,u)
    sweep('Blütenstiele',[Z*228,Z*259-X*7,Z*296-X*34],[5,4,4],'6cb043')
    for bud,p,d in [(True,Z*278, (Z+X*.12).normalized()),(False,Z*290-X*27,(-X+Z*.54-Y*.36).normalized())]:
        u=d.cross(Y).normalized()
        v=d.cross(u)
        def around(a): return u*cos(a)+v*sin(a)
        sweep('Knospe' if bud else 'Blütenglocke',[p+d*h for h in [0,8,19,31,42,50]],
             [4,13,18,17,10,2] if bud else [5,14,19,19,14,10],
             ['66b443','96c945','e5df59','f5eb7a','ffdd64'] if bud else ['75a841','e8b257','ffbc79','ffd391','ffdf9a'])
        for j in range(5):
            n=around(tau*j/5)
            if bud:
                sweep('Kelch',[p+d*h+n*r for h,r in [(0,2),(11,12),(22,17),(35,16)]],[3,10,8,.6],'6abd44',.46,d.cross(n))
            else:
                sweep('Blütenzipfel',[p+d*h+n*r for h,r in [(26,12),(39,10),(49,10),(57,17),(60,28),(58,38),(53,44)]],
                      [9,10,9,10,9,6,.6],['ffbd82','ffd494','ffdf98','ffd18d','ffae76','ff9161'],.32,d.cross(n))
                q=p+d*60+n*6
                sweep('Staubfäden',[p+d*44,q,q+d*4],[1.2,1.1,.7],'ffe166')
                sweep('Pollen',[q,q+d*3,q+d*5],[1,2.1,1],'85432a')

temp=Path('.baumwerk/tatze').resolve()
temp.mkdir(exist_ok=True)
output=Path(sys.argv[-1]).resolve() if '--' in sys.argv else temp
for idx,(name,model) in enumerate([('Blue Flower',blue),("Bear's Paw",bear)]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    model()
    scene=bpy.context.scene
    height=json.loads(Path('tree_sizes.json').read_text())[name]
    coords=[p.z for points,_,_ in groups.values() for p in points]
    assert min(coords)==0
    scale=height/max(coords)
    materials={}
    for label,(points,faces,colors) in groups.items():
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata([p*scale for p in points],[],faces)
        mesh.update()
        assert not mesh.validate()
        obj=bpy.data.objects.new(label,mesh)
        scene.collection.objects.link(obj)
        keys=list(dict.fromkeys(colors))
        for c in keys:
            if c not in materials:
                m=materials[c]=bpy.data.materials.new(c)
                m.use_nodes=True
                shader=m.node_tree.nodes.get('Principled BSDF')
                m.diffuse_color=shader.inputs['Base Color'].default_value=tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
                shader.inputs['Roughness'].default_value=.74
            mesh.materials.append(materials[c])
        for poly,c in zip(mesh.polygons,colors):
            poly.material_index=keys.index(c)
            poly.use_smooth=True
    center=Z*height*.495
    scene.world=bpy.data.worlds.new('Studio')
    scene.world.color=(.54,.54,.54)
    for pos,power in [((-4,-5,7),370),((3,1,6),310),((4,-4,3),145)]:
        bpy.ops.object.light_add(type='AREA',location=V(pos)*height*.25)
        o=bpy.context.object
        o.data.energy=power*(height*.25)**2
        o.data.size=height
        o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=height*1.28
    cam.data.clip_start=.001
    def camera(pos):
        cam.location=center+V(pos)*height
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    camera((0,-3,.88 if idx==0 else .58))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.region_3d.view_location=center
            sp.region_3d.view_distance=height*1.8
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    scene.render.engine='CYCLES'
    scene.cycles.samples=6
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.render.resolution_x=scene.render.resolution_y=1200
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output/(name+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(output/(name+'.glb')),export_normals=True)
    scene.render.resolution_percentage=40
    for j in range(2):
        if j: camera((2,3,1))
        scene.render.filepath=str(temp/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

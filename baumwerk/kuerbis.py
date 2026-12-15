"""bash .baumwerk/run -t 3 -P baumwerk/kuerbis.py"""
from math import *
from pathlib import Path
import bpy, json, sys
from mathutils import Vector as V

X,Y,Z=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def radial(a):return X*sin(a)-Y*cos(a)
def mat(name,c):
    m=bpy.data.materials.new(name)
    rgba=tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    m.diffuse_color=rgba
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',rgba),('Emission Color',rgba),('Emission Strength',.16),('Roughness',.8),('Specular IOR Level',.09)]:
        p.inputs[key].default_value=val
    return m

def mesh(name,v,f,m,smooth=True):
    data=bpy.data.meshes.new(name)
    data.from_pydata(v,[],f)
    data.update()
    assert not data.validate()
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    if isinstance(m,list):
        unique=list(dict.fromkeys(m))
        for color in unique:data.materials.append(color)
        data.polygons.foreach_set('material_index',[unique.index(c) for c in m])
    else:data.materials.append(m)
    if smooth:data.polygons.foreach_set('use_smooth',[True]*len(f))
    return obj

def surface(label,rows,color,n=48):
    v=[row(tau*j/n) for row in rows for j in range(n)]
    f=[tuple(reversed(range(n)))]
    cs=[color(0,0)]
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            f.append((a,b,b+n,a+n))
            cs.append(color(i,tau*(j+.5)/n))
    f.append(tuple(range(len(v)-n,len(v))))
    return mesh(label,v,f,cs+[color(len(rows)-1,0)])

def turn(label,p,d,profile,c,n=40):
    d=d.normalized()
    x=d.orthogonal().normalized()
    y=d.cross(x)
    return surface(label,[lambda a,h=h,r=r:p+d*h+r*(x*cos(a)+y*sin(a)) for h,r in profile],
                   lambda i,a:c[min(i,len(c)-1)] if isinstance(c,list) else c,n)

def octopus():
    wood=mat('Rinde','936932')
    ring=mat('Saugnapf','bc8953')
    hole=mat('Vertiefung','835027')
    trunk=[(0,57),(6,57),(40,53),(83,46),(124,37),(160,25),(191,22)]
    surface('Stamm',[lambda a,h=h,r=r:Z*h+X*(h/180)**2*8+r*radial(a) for h,r in trunk],lambda i,a:wood)
    for h,r,size in [(42,52,24),(96,43,20),(137,34,16)]:
        u=radial(.83)
        turn('Saugnapf',u*r+Z*h+X*(h/180)**2*8,u+.2*Z,
             [(size*k,size*s) for k,s in [(-.59,.78),(-.12,.98),(.08,1),(.2,.94),(.25,.78),(.24,.43),(.19,.33),(.04,.28)]],
             [wood,ring,ring,ring,ring,ring,hole,hole])
    green=mat('Krone','71b331')
    shade=mat('Unterseite','437d39')
    # Six hanging lobes rounded under the canopy.
    profile=[(3,180,0),(60,177,1),(94,178,3),(112,188,4),(122,202,4),(126,220,4),(124,242,3),(117,262,2),(105,284,1),(89,304,0),(72,319,0),(51,331,0),(29,338,0),(10,341,0),(2,341.3,0)]
    def point(a,r,h,l):
        valley=(.5-.5*cos(6*a))**2
        return radial(a)*(r-l*4*valley)+Z*(h+l*(5*valley-1))+X*4
    surface('Krone',[lambda a,r=r,h=h,l=l:point(a,r,h,l) for r,h,l in profile],lambda i,a:shade if i<2 else green,120)
    dark=mat('Augen','285f33')
    for a in [-.45,-.145]:
        center=point(a,110,275,1.4)
        along=(Z-radial(a)*.56).normalized()
        turn('Auge',center,along,[(-8,1),(-6,3.5),(-3,5),(1,5.3),(5,4),(8,1)],dark)
    p=X*4+radial(-.9)*105+Z*265
    turn('Trichter',p,radial(-1.04)+Z*.35,[(0,8),(21,9),(49,13),(51,24),(54,28),(59,29),(63,27),(65,22),(65,18),(63,16),(55,15),(49,8),(25,5)],[green]*9+[shade,dark,dark,dark])

def cactus():
    greens=[mat('Rippe',c) for c in ['398c09','5dbd19','76ce39']]
    white=mat('Dornen','fffef3')
    def point(a,t):
        b=(.5+.5*cos(a*10))**.61
        return radial(a)*(120+28*b)*cos(t)+Z*(130+(112+18*b)*sin(t))
    surface('Kugel',[lambda a,t=t:point(a,t) for t in [i*pi/80 for i in range(-39,40)]],
            lambda i,a:greens[2 if i>=70 else int(sin(10*a)>0)],160)
    verts,faces=[],[]
    for k in range(10):
        a=k*tau/10
        x=radial(a+pi/2)
        for j in range(-2,3):
            t=.55*j
            p=point(a,t)
            d=(radial(a)*cos(t)+Z*sin(t)*1.14).normalized()
            y=d.cross(x)
            size=1-.12*abs(j)
            for l in range(7):
                angle=l*tau/7+j*1.14+k*.71
                u=x*cos(angle)+y*sin(angle)
                w=d.cross(u)
                i=len(verts)
                for q in range(6):
                    verts.append(p-d*1.4+3.4*size*(w*cos(q*pi/3)+d*sin(q*pi/3)))
                verts.append(p+(u*(34 if l%2 else 29)+d*7)*size)
                faces.append(tuple(reversed(range(i,i+6))))
                for q in range(6):faces.append((i+q,i+(q+1)%6,i+6))
    mesh('Sternbüschel',verts,faces,white,False)

def pumpkin():
    orange=mat('Schale','f99604')
    dark=mat('Fruchtfleisch','995105')
    deep=mat('Innenraum','512900')
    def point(a,t):
        rib=(.5+.5*cos(10*a))**.6
        return radial(a)*(136+18*rib)*cos(t)+Z*(125+sin(t)*(114+11*rib)-13*exp(-40*cos(t)**2)*sin(t))
    fruit=surface('Kürbis',[lambda a,i=i:point(a,pi*i/100) for i in range(-49,50)],lambda i,a:orange,180)
    fruit.data.materials.append(dark)
    fruit.data.materials.append(deep)
    for coords in [[(x-39,126),(x+39,126),(x,186)] for x in [-60,60]]+[
        [(-98,86),(-96,101),(-83,118),(-72,107),(-53,97),(-55,80),(-36,77),(-34,90),(-16,87),(0,86),(16,87),(34,90),(36,77),(55,80),(53,97),(72,107),(83,118),(96,101),(98,86),(94,72),(85,58),(70,46),(48,36),(30,31),(10,28),(10,53),(-10,53),(-10,28),(-30,31),(-48,36),(-70,46),(-85,58),(-94,72)]]:
        n=len(coords)
        if n>3:coords.reverse()
        cutter=mesh('Schnitt',[V((x,y,z)) for y in [-190,-64] for x,z in coords],
            [tuple(range(n)),tuple(reversed(range(n,2*n)))]+[((i+1)%n,i,i+n,(i+1)%n+n) for i in range(n)],[deep,deep]+[dark]*n,False)
        mod=fruit.modifiers.new('Schnitzerei','BOOLEAN')
        mod.operation='DIFFERENCE'
        mod.material_mode='TRANSFER'
        mod.object=cutter
        bpy.context.view_layer.objects.active=fruit
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
    green=mat('Stiel','699900')
    turn('Kelch',Z*230,Z,[(0,33),(9,45),(14,37),(18,15),(22,9)],green)
    stem=[(0,242,14),(-4,252,10),(-5,262,9),(-3,270,9),(4,278,10),(17,287,11),(30,295,12),(44,302,15)]
    rows=[]
    for j,(x,z,r) in enumerate(stem):
        tilt=min(j*.18,1.08)
        rows.append(lambda a,x=x,z=z,r=r,tilt=tilt:X*x+Z*z+r*(Y*sin(a)+(X*cos(tilt)-Z*sin(tilt))*cos(a)))
    surface('Stiel',rows,lambda i,a:green,12)

def finish(name,number):
    sc=bpy.context.scene
    height=json.loads(Path('tree_sizes.json').read_text())[name]
    vertices=[v for obj in sc.objects for v in obj.data.vertices]
    low=min(v.co.z for v in vertices)
    scale=height/(max(v.co.z for v in vertices)-low)
    for v in vertices:v.co=(v.co-low*Z)*scale
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.42,.43,.48)
    center=Z*height*.5
    for pos,power in [((4,-4,6),235),((-3,-3,3),97),((0,3,4),116)]:
        bpy.ops.object.light_add(type='AREA',location=V(pos)*height/3)
        obj=bpy.context.object
        obj.data.energy=power*(height/3)**2
        obj.data.size=height
        obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=height*[1.35,1.52,1.24][number]
    def aim(pos):
        cam.location=center+V(pos)*height
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    aim((0,-3,.43))
    sc.render.engine='CYCLES'
    sc.cycles.samples=24
    sc.render.resolution_x=sc.render.resolution_y=1200
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.region_3d.view_location=center
            sp.region_3d.view_distance=height*2
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    out=Path.cwd()/'Modelle'/name
    bpy.ops.wm.save_as_mainfile(filepath=str(out)+'.blend',compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out)+'.blend')
    sc=bpy.context.scene
    cam=sc.camera
    for obj in sc.objects:
        if obj.type=='MESH':assert not obj.data.validate()
    bpy.ops.export_scene.gltf(filepath=str(out)+'.glb',export_format='GLB',export_cameras=False,export_lights=False,export_normals=True,export_texcoords=False)
    sc.cycles.samples=3
    sc.render.resolution_percentage=30
    for j,pos in enumerate([(0,-3,.43),(2,2,.9)]):
        aim(pos)
        sc.render.filepath=str(Path.cwd()/'.baumwerk'/f'kuerbis{number}{j}.png')
        bpy.ops.render.render(write_still=True)

for i in list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    [octopus,cactus,pumpkin][i]()
    finish(['Octopus','Ball Cactus','Pumpkin'][i],i)

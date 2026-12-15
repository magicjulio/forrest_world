"""bash .baumwerk/run -t 2 -P baumwerk/himmel.py -- 0 1 2
Build the clouds and cedar from the measured outlines of the Phase 4 artwork.
"""
from math import *
from pathlib import Path
import bpy
import sys
from mathutils import Vector as V

OUT = Path.cwd() / 'Modelle'
TEST = Path.cwd() / '.baumwerk/himmel'
TEST.mkdir(parents=True,exist_ok=True)
OUT.mkdir(exist_ok=True)
X,Y,Z = V((1,0,0)), V((0,1,0)), V((0,0,1))

def material(name, color, glow=.2):
    rgba=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m=bpy.data.materials.new(name)
    m.diffuse_color=rgba
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgba
    p.inputs['Emission Color'].default_value=rgba
    p.inputs['Emission Strength'].default_value=glow
    p.inputs['Roughness'].default_value=.84
    p.inputs['Specular IOR Level'].default_value=.12
    return m

def add(label,verts,faces,color):
    v,f,m = groups.setdefault(label,([],[],[]))
    n=len(v)
    v.extend(verts)
    f.extend(tuple(j+n for j in face) for face in faces)
    m.extend(color if isinstance(color,list) else [color]*len(faces))

def bridge(f,start,N):
    for j in range(N):
        a,b=start+j,start+(j+1)%N
        f.append((a,b,b+N,a+N))

def tube(label, points, radii, mats, N=14, step=1):
    """Catmull-Rom interpolation with a parallel-transport frame."""
    pts = [V((*p,r)) for p,r in zip(points,radii)]
    ctrl=[pts[0]*2-pts[1],*pts,pts[-1]*2-pts[-2]]
    path=[]
    for a,b,c,d in zip(ctrl,ctrl[1:],ctrl[2:],ctrl[3:]):
        for j in range(step):
            u=j/step
            path.append(b+((c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)*.5)
    path.append(pts[-1])
    v,f=[],[]
    x=X.copy()
    for i,h in enumerate(path):
        z=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).xyz.normalized()
        if i==0 and h.z==0:z=Z
        if abs(x.dot(z))>.985:x=z.orthogonal()
        y=z.cross(x).normalized()
        x=y.cross(z).normalized()
        for j in range(N):
            t=tau*j/N
            v.append(h.xyz+h.w*(x*cos(t)+y*sin(t)))
        if i:bridge(f,(i-1)*N,N)
    f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    if isinstance(mats,list):mats=[mats[j%len(mats)] for j in range(len(f))]
    add(label,v,f,mats)

def ball(label,p,r,m,N=24):
    v=[p-Z*r[2]]
    f=[]
    for i in range(1,N//2):
        a=pi*(2*i/N-.5)
        for j in range(N):
            q=tau*j/N
            v.append(p+V((r[0]*cos(q)*cos(a),r[1]*sin(q)*cos(a),r[2]*sin(a))))
        if i>1:bridge(f,1+(i-2)*N,N)
    v.append(p+Z*r[2])
    for j in range(N):
        k=(j+1)%N
        f.extend([(0,k+1,j+1),(len(v)-1,len(v)-1-N+j,len(v)-1-N+k)])
    add(label,v,f,m)

def screen(x,y,depth):
    return V(((x-240)/100,depth,1.98+(2.4-y/100)*sqrt(1+.156**2)-depth*.156))

def swirl(label,p,r,ink,q,phase,side=-1):
    """Raised tapering scroll, conforming to the curved face of a puff."""
    pts=[]; widths=[]
    for k in range(41):
        u=k/40
        a=phase+u*2.3*pi
        l=.992-.96*u
        pts.append(p+V((r[0]*l*cos(a),side*r[1]*sqrt(1-l*l)*(1-.19*max(0,1-7*u)),r[2]*l*sin(a))))
        widths.append(min(r[0],r[2])*(.019+q*(1-u)**.68)*min(1,.01+u*7))
    tube(label,pts,widths,ink,8)

def cedar():
    # The three crowns are deliberately planar four-sided pyramids.
    brown=material('Rinde','825607')
    shade=material('Schattenseite','604009')
    green=material('Junge Nadeln','77a71a')
    forest=material('Waldgrün','528309')
    dark=material('Unterseite','315a10')
    angle=-1.84
    def corners(z,r):
        return [V((cos(angle+i*pi/2)*r,sin(angle+i*pi/2)*r,z)) for i in range(4)]
    v=corners(0,.27)+corners(3.14,.245)
    f=[]
    bridge(f,0,4)
    add('Stamm',v,f+[(3,2,1,0),(4,5,6,7)],[brown,shade,brown,shade,shade,brown])
    for i,(z,r,h) in enumerate([(1.24,1.57,2.95),(2.14,1.20,3.54),(2.94,.915,4.01)]):
        v=corners(z,r)+[Z*h]
        f=[(j,(j+1)%4,4) for j in range(4)]+[(3,2,1,0)]
        add('Krone %d'%(i+1),v,f,[green,forest,green,forest,dark])

def moon():
    wood=[material('Zimt','99623c'),material('Honig','b07d4f'),material('Umbra','885632')]
    bark=[wood[k] for k in (0,1,1,0,0,0,2,0,0,1,1,0)]
    tube('Stamm',[(0,0,0),(.02,0,.2),(0,0,.55),(0,0,.94),(-.08,0,1.25),(0,0,2.11)],[.37,.34,.32,.34,.29,.12],bark,12,3)
    for i in range(9):
        a=-1.5+tau*i/9
        d=V((cos(a),sin(a),0))
        length=[.8,.65,.73,.68,.8,.67,.72,.83,.68][i]
        tube('Wurzeln',[d*.2+Z*.66,d*.30+Z*.30,d*.48+Z*.17,d*length+Z*.025],[.115,.12,.083,.012],bark,12,4)
    for i in range(6):
        d=V((cos(i*tau/6),sin(i*tau/6),0))
        tube('Äste',[d*.16+Z*.85,d*.39+Z*1.14,d*.77+Z*1.51,d+Z*1.89],[.135,.083,.064,.03],bark,12,3)
    blue=[material('Mitternacht '+str(i),c,.37) for i,c in enumerate(['2b4170','334f7d','416d91','397599','478bad','4f98b2'])]
    ink=[material('Spirale '+str(i),c,.34) for i,c in enumerate(['1d385f','26456e','2d537b','30648a','39789a','4385a1'])]
    ball('Nacht',V((0,.1,2.46)),(1.33,1.12,1.12),blue[1],40)
    def puff(x,y,d,w,h,b,c,phase=None,side=-1):
        p=screen(x,y,d)
        radii=(w,b,h)
        ball('Wolkenmeer',p,radii,blue[c],32)
        if phase!=None:swirl('Wolkenwirbel',p,radii,ink[c],.15,phase,side)
    # Back hemisphere and the blue sky surrounding the moon.
    for j in range(10):
        a=tau*j/10
        puff(240+87*cos(a),196-73*sin(a),.73,.47,.45,.46,int(2.4+1.9*sin(a)),a,1)
    for k in range(8):
        x=1 if k<4 else -1
        a=(k%4-1.5)*.51
        puff(240+114*x*cos(a),195+99*sin(a),.33,.36,.38,.42,4-k%4)
    puff(235,202,1.19,.67,.63,.36,3,1.2,1)
    for args in [
        (150,133,-.14,.31,.36,.50,2),(207,108,-.14,.44,.44,.54,3,2.6),
        (270,120,-.1,.42,.45,.56,4),(321,122,-.2,.39,.39,.5,4,0),
        (343,161,-.18,.36,.35,.47,4),(359,200,-.23,.40,.39,.53,4),
        (338,253,-.18,.36,.38,.54,2,.4),(295,281,-.1,.42,.36,.56,1),
        (234,286,-.12,.47,.39,.51,0),(191,276,0,.39,.40,.61,1),
        (141,274,-.11,.34,.35,.52,0),(125,233,-.26,.39,.37,.45,1),
        (119,177,-.31,.39,.4,.42,1,2.85),(166,191,-.7,.39,.43,.45,2)]:
        puff(*args)
    lunar=material('Mondlicht','ffdb8d',.89)
    p=screen(251,189,-1.03)
    ball('Vollmond',p,(.683,.43,.681),lunar,56)
    crater=material('Mondflecken','f5c769',.83)
    for x,z,w in [(.42,.17,.08),(.30,.21,.046),(-.22,.39,.05)]:
        y=-.43*sqrt(1-(x*x+z*z)/.683**2)
        ball('Mondflecken',p+V((x,y,z)),(w,.022,w),crater)
    for args in [
        (208,182,-1.32,.37,.43,.28,2,1.95),(236,162,-1.36,.213,.25,.21,3),
        (181,179,-1.31,.29,.32,.27,2),(181,203,-1.4,.238,.218,.2,1,2.98),
        (249,193,-1.41,.28,.32,.22,3),(214,242,-1.30,.45,.37,.34,1),
        (241,270,-1.31,.32,.32,.24,1,2.7),(276,239,-1.33,.39,.34,.27,3,2.45),
        (284,216,-1.44,.305,.25,.22,3),(300,209,-1.49,.18,.21,.15,4),
        (310,237,-1.42,.24,.21,.2,3),(180,259,-1.34,.33,.32,.25,2,.91),
        (207,246,-1.49,.29,.27,.25,2,1.1),(239,258,-1.47,.28,.24,.23,2)]:
        puff(*args)

def celestial():
    bark=[material('Sandelholz','956f49'),material('Rindenfalz','654930'),material('Kernholz','83603f')]
    wood=[bark[k] for k in (0,0,0,2,1,2,2,1,1,0,0,0)]
    def bough(ps,rs,gr='Äste'):
        tube(gr,ps,rs,wood,12,4)
    bough([(-.18,0,0),(-.22,0,.24),(-.31,0,.71),(-.30,0,1.23),(-.19,0,1.77),(-.27,0,2.2),(-.45,0,2.7),(-.49,0,3.06)],[.53,.48,.4,.36,.22,.187,.134,.078],'Stamm')
    bough([(-.34,0,1.23),(.08,0,1.59),(.55,.02,1.76),(1.24,.03,1.92),(1.55,0,2.18)],[.32,.177,.127,.072,.025])
    bough([(.46,0,1.72),(.79,0,1.98),(.82,0,2.37)],[.104,.087,.04])
    bough([(-.26,0,2.03),(-.78,0,2.31),(-1.16,0,2.76)],[.152,.107,.041])
    bough([(-.38,0,1.10),(-.74,-.08,1.31),(-.93,-.13,1.64)],[.143,.085,.032])
    bough([(-.3,0,2.39),(-.15,.42,2.63),(.25,.68,2.86)],[.13,.09,.04])
    warm=[material('Abendrot '+str(i),c,.42) for i,c in enumerate(['c5a6a4','dab3a3','ebbfa0','ffda93','f7d8b8','ffe4bf'])]
    curls=[material('Lichtkante '+str(i),c,.36) for i,c in enumerate(['b28990','bd9284','d99b76','e7af60','e6b486','ecc190'])]
    def cloud(tag,x,y,d,w,h,depth,c,bumps):
        p=screen(x,y,d)
        ball(tag,p,(w,depth,h),warm[c],32)
        for tx,ty,sz,clr,phase in bumps:
            anchor=screen(x+w*tx*100,y+h*ty*100,d-depth*(1.015-.29*abs(tx)))
            shape=(sz,sz*.84,sz)
            ball(tag,anchor,shape,warm[clr],32)
            if phase!=None:swirl('Goldene Windungen',anchor,shape,curls[clr],.09,phase)
        for j in range(6):
            a=tau*j/6
            center=p+V((.66*w*cos(a),.48*depth,.56*h*sin(a)))
            v=h*(.66+.08*sin(4*a))
            ball(tag,center,(v,v*.78,v),warm[c],24)
            if j%2==0:swirl('Goldene Windungen',center,(v,v*.78,v),curls[c],.09,a,1)
    cloud('Westwind',180,132,.12,1.12,.52,.75,4,[
        (-.94,.04,.26,3,None),(-.69,.13,.34,3,None),(-.57,.45,.278,4,4),
        (-.51,-.17,.253,5,None),(-.29,-.39,.373,5,None),(-.235,.28,.213,5,2.6),
        (.026,-.17,.281,5,None),(.14,.14,.192,5,1.4),(.38,-.1,.26,5,None)])
    cloud('Morgenrot',284,174,.22,.69,.416,.60,2,[
        (-.96,-.09,.174,4,None),(-.65,-.18,.266,5,None),(-.25,.04,.19,4,None),
        (.19,-.12,.25,1,None),(.81,.02,.28,3,None)])
    cloud('Ostwind',347,155,-.15,.73,.47,.61,4,[
        (-.67,.24,.214,3,None),(-.35,-.18,.25,3,None),(-.26,-.59,.219,3,None),
        (.02,-.64,.204,4,None),(.19,-.28,.173,5,3.14),(.35,.15,.25,5,None),
        (.76,-.07,.23,4,None),(.94,.48,.24,3,None)])
    cloud('Sonnenstaub',398,201,-.25,.516,.29,.36,3,[
        (-.65,.24,.223,3,None),(-.38,-.24,.196,5,None),(-.06,.02,.25,5,None),
        (.43,-.013,.16,5,None),(.77,.296,.174,5,.9)])
    cloud('Wolkenknospe',126,267,-.23,.48,.263,.34,4,[
        (-.67,-.03,.168,4,2.2),(-.31,.19,.175,4,None),(.12,-.45,.197,5,None),
        (.1,.40,.18,4,2.4),(.67,.04,.17,5,None)])

def finish(name,idx):
    sc=bpy.context.scene
    for label,(v,f,cs) in groups.items():
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata(v,[],f)
        mesh.update()
        assert not mesh.validate(),label
        obj=bpy.data.objects.new(label,mesh)
        sc.collection.objects.link(obj)
        mats=list(dict.fromkeys(cs))
        for m in mats:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',[mats.index(m) for m in cs])
        if label in ['Wolkenmeer','Vollmond','Wolkenwirbel','Goldene Windungen','Morgenrot','Westwind','Ostwind','Sonnenstaub','Wolkenknospe']:
            mesh.polygons.foreach_set('use_smooth',[True]*len(f))
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.42,.43,.5)
    for pos,power in [((-3,-5,7),180),((3,1,6),130),((4,-4,3),107)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object
        o.data.energy=power
        o.data.shape='DISK'
        o.data.size=5
        o.rotation_euler=(Z*2-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.8
    sc.render.engine='CYCLES'
    sc.cycles.samples=24
    sc.cycles.max_bounces=3
    sc.cycles.use_denoising=True
    sc.render.resolution_x=sc.render.resolution_y=1440
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.region_3d.view_location=Z*1.98
            sp.region_3d.view_distance=6.6
            sp.region_3d.view_rotation=V((0,1,-.156)).to_track_quat('-Z','Y')
    cam.location=(0,-10,3.54)
    cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(name+'.blend')))
    for m in bpy.data.materials:m.use_backface_culling=False
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',export_cameras=False,export_lights=False,export_normals=False,export_texcoords=False)
    sc=bpy.context.scene
    sc.cycles.samples=4
    sc.render.resolution_percentage=34
    for j,loc in enumerate([(0,-10,3.54),(7,7,4.5)]):
        sc.camera.location=loc
        sc.camera.rotation_euler=(Z*1.98-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(TEST/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

for i in list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    (celestial,moon,cedar)[i]()
    finish(['Celestial Tree','Moon Tree','Cedar'][i],i)

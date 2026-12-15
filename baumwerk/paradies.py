"""bash .baumwerk/run -P baumwerk/paradies.py -- --publish
Mesh helpers adapted from frucht.py. Coordinates measured in phase-4 pixels.
"""
from math import *
from pathlib import Path
import bpy
import sys
from mathutils import Vector as V

OUT = Path.cwd() / ("Modelle" if "--publish" in sys.argv else ".baumwerk/paradies")
TEST = Path.cwd() / '.baumwerk/paradies'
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

import random
def D(a):return X*cos(a)+Y*sin(a)
def palette(title,colors,glow=.22):
    return [material(title+str(i),c,glow) for i,c in enumerate(colors.split())]
import json
def P(x,z,y=0): return V((x-240,y,440-z))

def blade(label,a,b,w,t,bend,m,side=X,split=None,expo=.82):
    # Convex sections along a curved midrib.
    v=[];f=[];cs=[]
    steps,N=(4,6) if label in ("Tannenzweige","Rosetten") else (12,10)
    for i in range(steps+1):
        u=i/steps
        h=max(.014,sin(pi*u)**expo)
        p=a.lerp(b,u)+bend*(4*u*(1-u))
        d=(b-a+bend*(4-8*u)).normalized()
        n=d.cross(side).normalized()
        s=n.cross(d)
        for j in range(N):
            ang=j*tau/N
            v.append(p+h*(w*s*cos(ang)+t*n*sin(ang)))
        if i:
            bridge(f,(i-1)*N,N)
            cs.extend([split if split and 3<=j<=7 else m for j in range(N)])
    add(label,v,f+[tuple(range(N-1,-1,-1)),tuple(range(steps*N,(steps+1)*N))],cs+[m,m])

def bird():
    greens=palette('Smaragd','10483b 15543f 1c6246 2c704c 408351 62a259 85ba56')
    stems=palette('Stiele','1e5643 387454 56955d 74ad5e')
    orange=palette('Flammen','ce5228 ee7025 ff9725 ffb62c ffd957 ffe998 fff6bb')
    red=palette('Schiffchen','a43854 c15369 de6e80 f48f9d f7adab')
    iris=palette('Iris','613484 8749c9 ce94fa')
    for i,(x,z,y,k) in enumerate([(155,136,68,1),(96,213,50,0),(305,155,60,2),(342,166,45,3),(211,180,85,1),(287,191,21,3),(395,280,29,4),(382,397,-6,3),(117,284,15,1),(172,199,22,2),(263,234,9,3),(68,331,-42,1),(193,296,-60,2),(359,295,-52,4)]):
        a=P(240+(x-240)*.17,443,y*.32)
        b=P(x,z,y)
        c=a.lerp(b,.35)+V((0,0,-25 if z<300 else -3))
        bow=Z*min(26,abs(x-240)*.23)+Y*4
        tube('Blattstiele',[a,a.lerp(c,.52)-X*(x-240)*.052,c,c.lerp(b,.5)+bow,b],[7,6,5,2,.3],stems[min(3,k)],10,4)
        blade('Blätter',c,b,24 if z<300 else 21,6,bow,greens[k],V((1,.52*(-1)**i,(x-240)*.009)),greens[k+1])
    for x,z,y,k,sg in [(148,310,-14,0,-1),(213,223,-4,1,-1),(327,259,0,2,1),(273,325,-48,2,1)]:
        a=P(x,z,y)
        tube('Blütenstiele',[P(240+(x-240)*.23,443,y*.56),P(240+(x-240)*.43,z+41,y),a],[8,6,3],stems[k],14,6)
        for r in [-1,1]:
            end=a+X*(r*(76 if sg==r else 49))+Z*(16 if sg==r else -25)+Y*r*14
            blade('Hochblatt',a-Z*4-X*r*15,end,11,8,Z*(-13 if sg==r else 9),red[k],Z,red[k+1])
            blade('Saum',a+Z*3-X*r*11,end,3,7,Z*(-8 if sg==r else 11),red[k+2],Z)
        for j,(dx,dz,dy,bw) in enumerate([(-80,44,3,-16),(55,44,8,-11),(-39,78,6,-6),(25,78,0,-7),(-62,27,-10,-9),(63,29,-7,-9),(-36,29,-18,-6),(40,24,-19,-7)]):
            blade('Kelch',a+X*(dx*.04),a+V((dx,dy,dz)),9 if j<4 else 6,4,Z*bw-X*(dx*.1),orange[min(6,k+j//2)],V((1,.35,-dx/50)),orange[min(6,k+j//2+1)])
        blade('Zunge',a,a+V((sg*12,-8,68)),9,5,X*sg*4,iris[0],X,iris[k])

def guardian():
    wood=palette('Zimt','633a24 794827 93582e af713b d19050')
    water=material('Jade','60e6ae')
    land=palette('Wald','007c53 009e62 09b46c 31cf63')
    center=P(245,219)
    ball('Ozean',center,(139,139,135),water,80)
    for i,(lon,lat,w,h) in enumerate([(-.95,.49,.79,.43),(-.56,-.63,.65,.42),(-.47,.10,.18,.13),(-.22,.37,.09,.08),(.37,-.07,.21,.23),(1.17,.48,.54,.42),(1.13,-.23,.54,.32),(2.47,.18,.78,.62),(2.8,-.67,.31,.25),(-2.2,-.25,.42,.65),(-2.6,.64,.34,.24),(.2,1.31,.84,.21)]):
        v=[];f=[];cs=[]
        for j,(scale,r) in enumerate([(1,136),(.98,143),(.88,146),(.65,148),(.38,149),(.02,149)]):
            for l in range(48):
                a=tau*l/48
                t=scale*(1+.07*sin(5*a+i)+.04*cos(9*a-i)+.02*sin(15*a))
                b=lon+t*w*cos(a)
                c=lat+t*h*sin(a)+(.12 if i in (0,2) else -.055)*t*cos(a)
                v.append(center+r*(D(b-pi/2)*cos(c)+Z*.97*sin(c)))
            if j:
                bridge(f,(j-1)*48,48)
                cs.extend([land[0 if j==1 else 1 if j==2 else (3 if i==4 else 2)]]*48)
        add('Kontinente',v,f+[tuple(range(240,288))],cs+[cs[-1]])
    tube('Stamm',[P(240,430),P(245,409),P(232,389),P(251,357),P(249,326)],[34,26,25,20,20],wood[2],24,5)
    for i in range(7):
        d=D(i*tau/7)
        tube('Wurzeln',[P(240,403),P(240,417)+d*26,P(240,431)+d*44,P(240,433)+d*56],[19,16,10,3],wood[1],14,4)
    for i in range(4):
        d=D(i*pi/2-.38)
        tube('Tragäste',[P(246,364),P(244,349)+d*39,P(244,332)+d*80,P(244,310)+d*99],[18,14,9,2],wood[2],16,5)
    tube('Gabel',[P(243,367),P(270,345,-47),P(306,322,-83)],[14,9,1],wood[2],14,5)
    for j in range(4):
        ball('Astloch',P(220,390,-18-j*3),(14-j*3,6,14-j*3),wood[[3,1,2,0][j]])
    for j in range(3):
        tube('Rinde',[P(236,371+6*j,-19),P(246,376+6*j,-23),P(256,376+6*j,-17)],[.4,1.2,.3],wood[1],8,4)

def christmas():
    greens=palette('Tanne','0b3921 105329 146a29 23812c 4e9925')
    gold=palette('Stern','e79e21 fbc03c ffea71 fff7cc',.37)
    ruby=palette('Rot','c63a31 f06035 f49783')
    tube('Stamm',[Z*0,Z*370],[24,5],material('Holz','825026'))
    for i in range(10):
        h=24+i*34
        r=141-12*i
        tube('Krone',[Z*h,Z*(h+16),Z*(h+min(80,361-h))],[r*.89,r*.91,r*.38],greens[1],32)
        for j in range(21):
            a=tau*j/21+i*2.4
            d=D(a)
            for k in [-1,0,1]:
                blade('Tannenzweige',Z*min(358,h+54)+d*r*.54,Z*(h+3*sin(j*4)+7*abs(k))+D(a+.09*k)*(r+8-6*abs(k)),min(16,r*.22),9,-Z*13,greens[(i+j+k)%3],D(a+pi/2),expo=.45)
    def radius(h): return 147-.342*h
    for i in range(3):
        v=[];f=[]
        for j in range(145):
            u=j/144
            a=tau*u+i*2.13
            h=60+i*102+29*sin(2*a+.7*i)
            for dh,dr in [(-9,7),(-9,10),(9,10),(9,7)]:
                v.append(Z*(h+dh)+D(a)*(radius(h+dh)+dr))
            if j:bridge(f,(j-1)*4,4)
        add('Girlande',v,f,gold[2])
    for i in range(6):
        h=51+i*51
        count=round(radius(h)/10)
        for j in range(count):
            a=tau*j/count+i*1.07
            d=D(a);s=D(a+pi/2)
            p=Z*(h+11*sin(3*a))+d*(radius(h)+4)
            if (j+i)%4==0:
                bow(p+d*11,d,s,gold if j%3==0 else ruby)
            else:
                ball('Christbaumkugeln',p,(18,18,18),[gold[1],ruby[1],gold[3]][(j+i)%3])
                ball('Glanz',p+d*13+Z*9-s*6,(4,4,5),gold[3],12)
            spray=p-Z*21+s*22+d*4
            for k in range(10):
                blade('Rosetten',spray+d*9,spray+23*(s*cos(k*tau/10)+Z*sin(k*tau/10)),6,5,d*5,greens[(k+j)%4+1],s*(-sin(k*tau/10))+Z*cos(k*tau/10))
    bow(Z*338-Y*46,-Y,X,gold)
    v=[Z*390-Y*13,Z*390+Y*13];f=[]
    for i in range(10):
        a=tau*i/10
        v.append(Z*390+(X*sin(a)+Z*cos(a))*(26 if i%2==0 else 12))
        f.extend([(0,2+(i+1)%10,2+i),(1,2+i,2+(i+1)%10)])
    add('Stern',v,f,[gold[i%4] for i in range(20)])
    tube('Spitze',[Z*360,Z*390],[4,2],gold[0])
def bow(p,d,s,m):
    tube("Bindung",[p-d*26,p],[3,4],m[0],8)
    for k in [-1,1]:
        blade('Schleifen',p,p+s*k*36+Z*4,13,9,d*3,m[1],Z,m[0],.38)
        blade('Schleifen',p,p+s*k*21-Z*30,8,3,-Z*4,m[1],s,m[0],.19)
    ball('Knoten',p+d*6,(9,9,10),m[2],16)

def finish(name,idx):
    floor=min(p.z for v,f,c in groups.values() for p in v)
    top=max(p.z for v,f,c in groups.values() for p in v)
    height=json.loads(Path('tree_sizes.json').read_text())[name]
    scale=height/(top-floor)
    for vs,_,_ in groups.values():
        for p in vs:
            p.z-=floor
            p*=scale
    unit=height/3.95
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
        if label != 'Stern':
            mesh.polygons.foreach_set('use_smooth',[True]*len(f))
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.42,.43,.5)
    for pos,power in [((-3,-5,7),180),((3,1,6),130),((4,-4,3),107)]:
        bpy.ops.object.light_add(type='AREA',location=V(pos)*unit)
        o=bpy.context.object
        o.data.energy=power*unit**2
        o.data.shape='DISK'
        o.data.size=5*unit
        o.rotation_euler=(Z*2*unit-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.8*unit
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
            sp.region_3d.view_location=Z*1.98*unit
            sp.region_3d.view_distance=6.6*unit
            sp.region_3d.view_rotation=V((0,1,-.156)).to_track_quat('-Z','Y')
    cam.location=V((0,-10,3.54))*unit
    cam.rotation_euler=(Z*1.98*unit-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(name+'.blend')))
    for m in bpy.data.materials:m.use_backface_culling=False
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',export_cameras=False,export_lights=False,export_normals=True,export_texcoords=False)
    sc=bpy.context.scene
    sc.cycles.samples=2
    sc.render.resolution_percentage=34
    for j,loc in enumerate([(0,-10,3.54),(7,7,4.5)]):
        sc.camera.location=V(loc)*unit
        sc.camera.rotation_euler=(Z*1.98*unit-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(TEST/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

for i,name in enumerate(['Bird of Paradise','Christmas Tree','Planet Guardian']):
    if "--christmas" in sys.argv and i!=1: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    (bird,christmas,guardian)[i]()
    finish(name,i)

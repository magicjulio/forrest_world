"""bash .baumwerk/run -P baumwerk/haus.py -- 0 1 2
Prüfmodelle und Renderbilder in .baumwerk/haus. Grundformen aus wald.py.
"""
from math import *
from pathlib import Path
import bpy
import sys
from mathutils import Vector as V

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

import json, random
from random import uniform as U, choice
def palette(name,colors,glow=.22):
    return [material(name+' '+str(i+1),c,glow) for i,c in enumerate(colors.split())]
def D(a):return X*cos(a)+Y*sin(a)
def axes(n):
    x=n.orthogonal().normalized()
    return x,n.cross(x)
def oval(label,p,n,r,w,h,m,N=8):
    x,y=axes(n)
    v=[p-n*r]
    f=[]
    for i in range(1,5):
        a=pi*(i/5-.5)
        for j in range(N):
            t=tau*j/N
            v.append(p+n*(r*sin(a))+(x*(w*cos(t))+y*(h*sin(t)))*cos(a))
        if i>1:bridge(f,1+(i-2)*N,N)
    v.append(p+n*r)
    for j in range(N):
        k=(j+1)%N
        f.extend([(0,k+1,j+1),(len(v)-1,len(v)-1-N+j,len(v)-1-N+k)])
    add(label,v,f,m)

def tree():
    bark=palette('Ocker','ad7b1c b48320 a8731a')
    leaf=palette('Apfelgrün','538911 609e15 64a713 609f14 508715')
    tube('Stamm',[Z*0,Z*1.1,Z*1.56,Z*2.35],[.435,.36,.33,.23],bark,6)
    for s in (-1,1):
        tube('Äste',[Z*1.22,Z*1.52+X*s*.32,Z*1.84+X*s*.5,Z*2.3+X*s*.66],[.205,.18,.16,.12],bark,7)
    def crown(p,r,phase):
        v=[];f=[];cs=[]
        N=8
        for i,(z,w) in enumerate([(-.94,.45),(-.57,.86),(-.27,.99),(-.247,.964),(-.208,1.002),(.52,.92),(.96,.44)]):
            for j in range(N):
                a=tau*j/N+phase+[0,.14,.05,.05,.05,.23,.09][i]
                v.append(p+r*(D(a)*w*U(.96,1.04)+Z*(z+U(-.016,.016))))
            if i:
                bridge(f,(i-1)*N,N)
                cs.extend([leaf[choice([[0],[0,4],[1],[0],[1,2,3],[2,3]][i-1])] for j in range(N)])
        f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
        add('Kronen',v,f,cs+[leaf[0],leaf[2]])
    crown(V((.47,.07,2.61)),1.12,.02)
    crown(V((-.83,-.12,2.17)),.79,.16)

def sphere_dirs(k):
    for i in range(k):
        z=1-(2*i+1)/k
        yield D(i*2.39996)*sqrt(1-z*z)+Z*z

def geranium():
    green=palette('Smaragd','206443 257149 318854 3e9a5d 4da969')
    pink=palette('Rosa','cd7581 e78c96 f9acaf ffbdbe ffd0ce ffdbd5',.34)
    wine=material('Adern','c7557a')
    c=Z*1.31
    for j in range(5):
        p=D(j*tau/5)*.24
        tube('Stiele',[p,p*1.02+Z*.48,c+p*1.45],[.066,.072,.054],green[0],10,3)
    ball('Blattwerk',c,(1,1,.94),green[0])
    for n in sphere_dirs(62):
        p=c+n*.98
        n=(n+D(U(0,tau))*.19+Z*.06).normalized()
        x,y=axes(n)
        r=U(.3,.42)
        m=green[min(4,max(0,int(2+n.z*2+U(-.65,.65))))]
        v=[p+n*.08];f=[]
        for i in range(1,5):
            for j in range(40):
                t=tau*j/40
                w=r*i/4*(1-.032*(1-cos(8*t))**2*(i/4)**4)
                v.append(p+(x*cos(t)+y*sin(t))*w+n*(.11-.1*(i/4)**3+.012*cos(8*t)))
            if i>1:bridge(f,1+(i-2)*40,40)
        f.extend((0,1+j,1+(j+1)%40) for j in range(40))
        add('Gelappte Blätter',v,f,m)
        for j in range(8):
            t=tau*j/8
            a=x*cos(t)+y*sin(t)
            tube('Blattadern',[p+n*.092,p+a*r*.45+n*.113,p+a*r*.86+n*.054],[.009,.007,.002],green[min(4,green.index(m)+1)],5,2)
    for tip in [(-1.07,-.19,2.25),(-.02,-.26,2.49),(1.24,-.14,1.98),(1.1,-.13,2.11),(-.76,.7,2.15)]:
        q=V(tip)
        u=(q-c).normalized()
        tube('Triebe',[c,q-u*.22,q-u*.12,q],[.022,.014,.052,.002],green[4],8)
    for xx,yy,zz,r in [(-.1,-1.03,1.48,.49),(-.97,-.46,1.13,.34),(.89,-.63,1,.23),(.86,-.34,1.8,.34),(-.61,-.3,2.04,.32),(.18,.12,2.24,.31),(.73,.72,1.31,.36),(-.7,.72,1.51,.35),(0,1,1.87,.29)]:
        p=V((xx,yy,zz))
        tube('Stiele',[c,p],[.055,.031],green[1],8)
        ball('Blütendolden',p,(r*.8,)*3,pink[1],14)
        for n in sphere_dirs(27):
            if n.dot(p-c)<-.38:continue
            q=p+n*r*.84
            x,y=axes(n)
            color=min(4,max(0,int(2+1.6*n.z+(zz-1.5)+U(-.45,.45))))
            for j in range(5):
                t=j*tau/5+xx
                a=x*cos(t)+y*sin(t)
                b=n.cross(a)
                u=(a+n*.32).normalized()
                v=[q]
                f=[]
                for k in range(1,6):
                    for l in range(7):
                        w=l/3-1
                        v.append(q+r*(u*k/5*(.43-.084*w*w)+b*w*.154*sin(pi*k/6)**.68+n*(.042*w*w+.05*(k/5)**3)))
                    if k>1:
                        for l in range(6):
                            h=(k-2)*7+l+1
                            f.append((h,h+7,h+8,h+1))
                f.extend((0,h,h+1) for h in range(1,7))
                add('Blütenblätter',v,f,pink[color+j%2])
                if j<2:tube('Zeichnung',[q,u*r*.16+q+n*.012],[.009,.003],wine,5)
            ball('Blütenmitte',q+n*.01,(.021,)*3,pink[5],8)
def dandelion():
    green=palette('Wiese','165012 24781a 2b8a21 36962d 45aa3b 89b344')
    cream=palette('Flugschirme','fffedb fff8cb ffffee f6efbf d0ddaa b6cb92',.43)
    gold=palette('Sonnengelb','ff9900 ffb500 ffc907 ffe310 ffff23',.45)
    for i in range(10):
        a=i*tau/10+.25
        d=D(a);s=D(a+pi/2)
        h=[.33,.75,.44,.73,1.04,.26,.13,.18,.16,.19][i]
        length=U(1.05,1.44)
        path=[];v=[];f=[]
        for j,w in enumerate([.033,.052,.082,.14,.12,.25,.16,.31,.32,.26,.17,.009]):
            t=j/11
            q=d*length*t+Z*(.056+h*t+.21*sin(pi*t))+s*(.12*sin(pi*t))
            path.append(q)
            for k in range(-2,3):
                v.append(q+s*w*k/2-Z*(w*.2*abs(k)))
            if j:
                for k in range(4):
                    b=(j-1)*5+k
                    f.append((b,b+5,b+6,b+1))
        add('Rosette',v,f,green[2+i%3])
        tube('Mittelrippe',path,[.032-.0028*j for j in range(12)],green[5],7)
        for j in [5,7,9]:
            for k in [-1,1]:
                tube('Adern',[path[j-1],v[5*j+2+k],v[5*j+2+2*k]],[.015,.009,.002],green[5],5)
    for i,(x,y,z,r) in enumerate([(-.82,.05,2.1,.5),(-.035,-.26,1.96,.5),(.52,.22,2.76,.55),(.78,-.14,1.68,.51)]):
        p=V((x,y,z))
        tube('Stängel',[Z*0,p*.42-X*x*.28,p*.8-X*x*.12,p],[.067,.06,.055,.05],green[1],12,5)
        for j in range(8):
            d=D(j*tau/8)
            tube('Kelch',[p-Z*.33,p-Z*.48+d*.11,p-Z*.61+d*.2,p-Z*.72+d*.32],[.052,.08,.048,.002],green[0],8,3)
        if i<3:
            ball('Samenkugel',p,(r*.925,)*3,cream[3],28)
            for n in sphere_dirs(118):
                q=p+n*r
                oval('Pappus',q-n*.042,n,.068,.084,.085,choice(cream[:4]))
            n=V((-.035,-1,.19)).normalized()
            x1,y1=axes(n)
            q=p+n*r
            oval('Kern',q,n,.057,.176,.176,cream[5],16)
            for j in range(17):
                d=x1*cos(j*tau/17)+y1*sin(j*tau/17)
                e=q+d*r*U(.71,.81)-n*.115
                tube('Strahlen',[q+d*.08+n*.028,q+d*.24+n*.021,e],[.017,.02,.008],cream[4],6,3)
                oval('Spitzen',e,d,.062,.032,.039,cream[2])
                oval('Kern',q+d*.126+n*.032,d,.055,.031,.034,cream[4])
        else:
            n=V((.28,-.85,.85)).normalized()
            a,b=axes(n)
            oval('Körbchen',p,n,.16,.32,.32,gold[0],20)
            for ring in range(3):
                for j in range(19-ring*3):
                    t=j*tau/(19-ring*3)+ring
                    d=a*cos(t)+b*sin(t)
                    u=(d+n*(ring*.24-.14)).normalized()
                    q=p+d*(.34-.055*ring)+n*(.024+ring*.061)
                    oval('Zungenblüten',q,u,.205,.087,.078,gold[min(4,2+ring+int(d.z+.75))],12)
            for j in range(56):
                t=j*2.4
                d=a*cos(t)+b*sin(t)
                q=p+d*sqrt(j/56)*.215+n*(.213-.0012*j)
                oval('Röhrenblüten',q,n,.05,.032,.032,choice(gold[:3]))

def finish(name,idx):
    sc=bpy.context.scene
    low=min(p.z for v,f,m in groups.values() for p in v)
    high=max(p.z for v,f,m in groups.values() for p in v)
    scale=json.loads(Path('tree_sizes.json').read_text())[name]/(high-low)
    for v,f,m in groups.values():
        v[:]=[(p-Z*low)*scale for p in v]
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
        if label not in ['Kronen','Äste','Laubkranz','Stamm','Wurzeln','Rinde']:
            mesh.polygons.foreach_set('use_smooth',[True]*len(f))
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.42,.43,.5)
    for pos,power in [((-3,-5,7),180),((3,1,6),130),((4,-4,3),107)]:
        bpy.ops.object.light_add(type='AREA',location=V(pos)*scale)
        o=bpy.context.object
        o.data.energy=power*scale**2
        o.data.shape='DISK'
        o.data.size=5*scale
        o.rotation_euler=(Z*2*scale-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.8*scale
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
            sp.region_3d.view_location=Z*1.98*scale
            sp.region_3d.view_distance=6.6*scale
            sp.region_3d.view_rotation=V((0,1,-.156)).to_track_quat('-Z','Y')
    cam.location=V((0,-10,3.54))*scale
    cam.rotation_euler=(Z*1.98*scale-cam.location).to_track_quat('-Z','Y').to_euler()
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
        sc.camera.location=V(loc)*scale
        sc.camera.rotation_euler=(Z*1.98*scale-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(TEST/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

TEST=Path.cwd()/'.baumwerk/haus'
TEST.mkdir(parents=True,exist_ok=True)
OUT=TEST
for i in list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(381+i)
    groups={}
    (tree,geranium,dandelion)[i]()
    finish(['Treehouse','Geraniums','Dandelion'][i],i)

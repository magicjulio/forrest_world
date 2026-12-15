"""Aus dem Projektordner mit Blender -b -P baumwerk/klee.py ausführen."""
import bpy as b
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector as V
from pathlib import Path
from random import Random

OUT=Path('.baumwerk/klee').resolve()
OUT.mkdir(exist_ok=True,parents=True)
Z=V((0,0,1))
def D(a):return V((cos(a),sin(a),0))

def mesh(name,rings,col):
    n=len(rings[0])
    faces=[]
    for i in range(len(rings)-1):
        for j in range(n):
            k=i*n+j;l=i*n+(j+1)%n
            faces.append((k,l,l+n,k+n))
    faces.extend([tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))])
    data=b.data.meshes.new(name)
    data.from_pydata([p for ring in rings for p in ring],[],faces)
    assert not data.validate()
    if col not in mats:
        m=b.data.materials.new(col)
        m.use_nodes=True
        c=tuple((int(col[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        m.diffuse_color=c
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',c),('Roughness',.76),('Emission Color',c),('Emission Strength',.14)]:p.inputs[k].default_value=v
        mats[col]=m
    data.materials.append(mats[col])
    for p in data.polygons:p.use_smooth=True
    obj=b.data.objects.new(name,data)
    b.context.collection.objects.link(obj)
    return obj

def loft(name,profile,col,n=32):
    return mesh(name,[[V((x+w*cos(j*tau/n),y+d*sin(j*tau/n),z)) for j in range(n)] for z,x,y,w,d in profile],col) 

def oval(name,c,size,col,axis=Z):
    q=Z.rotation_difference(axis.normalized())
    x,y,z=size
    return mesh(name,[[V(c)+q@V((x*cos(a)*cos(t),y*sin(a)*cos(t),z*sin(t))) for a in [tau*j/20 for j in range(20)]] for t in [(i/12-.5)*3.11 for i in range(13)]],col)

def stroke(name,path,radii,col):
    path=list(map(V,path))
    rings=[]
    x=Z
    for i,p in enumerate(path):
        d=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        if abs(x.dot(d))>.98:x=d.orthogonal()
        y=d.cross(x).normalized();x=y.cross(d)
        rings.append([p+radii[i]*(x*cos(j*tau/10)+y*sin(j*tau/10)) for j in range(10)])
    mesh(name,rings,col)

import json

def stalk(p,col,base=.48):
    foot=V((p.x*base,p.y*base,0))
    path=[foot.lerp(p,t*t)+Z*p.z*t*(1-t) for t in (0,.16,.32,.5,.68,.85,1)]
    path[1].xy=foot.xy
    stroke('Stiel',path,[8,7,6,6,5,5,4],col)
    return path

def frame(n):
    x=V((1,0,0))
    y=n.cross(x).normalized()
    return y.cross(n),y

def clover():
    # Blattmitten und Ausrichtung in Bildkoordinaten relativ zum Wurzelstock
    for i,(x,y,z,r,a,h,col) in enumerate([
        (-148,3,134,60,.53,.44,'1f9f38'),(-96,12,225,65,.4,.52,'279965'),
        (-19,6,181,64,-.14,.55,'48a548'),(31,60,159,68,.4,2,'13843f'),
        (84,25,234,54,.28,.7,'8dc719'),(142,9,183,55,.19,.53,'68af1b'),
        (160,0,119,46,.2,.3,'32ad61'),(84,-8,108,58,.48,.56,'138438'),
        (-66,72,148,62,.05,2,'349d40'),(4,88,203,62,.28,2.4,'59ad28'),
        (-5,-49,100,55,.24,.85,'5da735'),(-93,-62,129,59,.55,.44,'8cca0b'),
        (-6,-24,262,56,.32,.48,'f5da03'),(111,-49,134,53,.45,.57,'ffdc04')]):
        p=V((x,y,z))
        stalk(p,['237d28','459735','176c32'][i%3])
        n=V((x*.001,-cos(h),sin(h))).normalized()
        X,Y=frame(n)
        for k in range(4):
            t=a+k*pi/2
            d=X*cos(t)+Y*sin(t)
            w=n.cross(d)
            rings=[]
            for l,bend in [(.01,.025),(.22,.21),(.43,.37),(.65,.47),(.75,.49),(.85,.46),(.94,.39),(.99,.31),(1,.25)]:
                ring=[]
                for j in range(24):
                    u=cos(tau*j/24)
                    v=sin(tau*j/24)
                    length=l-.19*l**6*(1-abs(u))**2
                    ring.append(p+r*(d*length+w*1.14*bend*u+n*(.11*sin(l*pi)+.14*abs(u)*l+.048*v)))
                rings.append(ring)
            # Kuppe mit zwei gerundeten Lappen und mittlerem Einschnitt
            mesh('Herzblatt',rings,col)
            if (i,k) in [(11,0),(4,3)]:
                c=p+r*(.70*d+.17*n)
                oval('Tau',c,(12,11,8),'c4eb5c',n)
                oval('Glanz',c+7*n+3*X+2*Y,(4,3,2),'fffde3',n)
        oval('Blattgrund',p,(7,7,6),col,n)

def leaf(p,d,width,col):
    w=Z.cross(d).normalized()
    n=d.normalized().cross(w)
    rings=[]
    vein=[]
    for i in range(13):
        t=i/12
        c=p+t*d+Z*17*sin(pi*t)
        b=width*(.02+sin(pi*t)**.86*(1.12-.33*t))
        rings.append([c+w*b*cos(a)+n*(.26*b*(1-abs(cos(a)))+1.6*sin(a)) for a in (tau*j/16 for j in range(16))])
        vein.append(c+n*(.26*b+1.45))
    mesh('Laub',rings,col)
    stroke('Mittelrippe',vein,[1.45-i*.1 for i in range(13)],'146827')

def bell(p,n,r,phase,col):
    X,Y=frame(n)
    def radial(a):return X*cos(a)+Y*sin(a)
    def ring(radius,z,spread=0,curl=0):
        points=[]
        for i in range(80):
            a=tau*i/80
            u=(.5+.5*cos(5*(a-phase)))**1.52
            points.append(p+r*(radial(a)*(radius+u*spread)+n*(z+u*curl)))
        return points
    mesh('Kelch',[ring(.07,-.12),ring(.27,.02),ring(.37,.21),ring(.375,.22,.115,.21),ring(.31,.22,.115,.21),ring(.19,.0)],'268332')
    profile=[(.12,.0,0,0),(.27,.16,.04,0),(.36,.38,.07,0),(.42,.56,.11,.015),(.49,.69,.18,.04),(.56,.76,.29,.06),(.59,.79,.41,.13)]
    rings=[ring(*q) for q in profile]
    rings.extend(ring(a-.022,b+.03,c,d) for a,b,c,d in reversed(profile))
    mesh('Glocke',rings,col)
    c=p+.81*r*n
    stroke('Griffel',[p,c],[3,2],'aba1ec')
    for k in range(5):
        d=radial(phase+tau*k/5)
        stroke('Narbe',[c,c+r*.11*d+n*3],[2.65,.85],'fff7ff')
        path=[p+r*(d*(a+e-.022)+n*(b+f+.03)) for a,b,e,f in profile[2:-1]]
        stroke('Blütenader',path,[1,1.3,1,.15],'6743b7')

def balloon():
    for i,(x,y,z,axis,r,a,col) in enumerate([
        (0,38,227,(0,.34,1),51,.24,'9167ee'),
        (-56,23,176,(-.65,-.35,.8),40,.8,'7848d9'),
        (59,28,197,(.42,-.45,.84),45,.17,'9567ee'),
        (-75,-1,113,(-.32,-1,.48),56,.22,'6639cb'),
        (90,0,137,(.32,-1,.47),52,.41,'8b58df'),
        (3,-52,154,(.09,-1,.36),73,-.08,'8150eb')]):
        p=V((x,y,z))
        path=stalk(p,['216f2b','30852d','379e3a'][i%3],.38)
        bell(p,V(axis).normalized(),r,a,col)
        if i!=1:
            d=[(45,76,15),None,(85,-58,-19),(-68,-54,-20),(17,63,18),(45,-80,-37)][i]
            leaf(path[[2,2,2,3,3,3][i]],V(d),34,['197535','257822','41a830','166a27','269135','1b8c2c'][i])

sizes=json.loads(Path('tree_sizes.json').read_text())
for name,build in [('Four-Leaf Clover',clover),('Balloon Flower',balloon)]:
    height=sizes[name]
    b.ops.wm.read_factory_settings(use_empty=True)
    mats={}
    build()
    sc=b.context.scene
    verts=[v for obj in sc.objects for v in obj.data.vertices]
    low=min(v.co.z for v in verts)
    scale=height/(max(v.co.z for v in verts)-low)
    for v in verts:v.co=(v.co-low*Z)*scale
    scale*=100
    b.ops.object.select_all(action='SELECT')
    b.context.view_layer.objects.active=sc.objects[0]
    b.ops.object.join()
    b.context.object.name=name
    b.ops.object.select_all(action='DESELECT')
    sc.world=b.data.worlds.new('Wiese')
    sc.world.color=(.36,.36,.36)
    for loc,power in [((-3,-4,6),430),((3,-2,4),240),((1,3,4),350)]:
        b.ops.object.light_add(type='AREA',location=V(loc)*scale)
        light=b.context.object
        light.data.energy=power*.49*scale**2
        light.data.size=4*scale
        light.rotation_euler=(Z*height*.5-light.location).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add()
    cam=sc.camera=b.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.8*scale
    sc.render.engine='CYCLES'
    sc.cycles.samples=6
    sc.cycles.use_denoising=True
    sc.render.resolution_x=sc.render.resolution_y=480
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    for j,d in enumerate([(0,-10,1.5),(7,7,3)]):
        cam.location=Z*height*.5+V(d)*scale
        cam.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler()
        if j==0:
            for area in b.context.screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active
                    sp.overlay.show_overlays=False
                    sp.shading.color_type='MATERIAL'
                    sp.region_3d.view_location=Z*height*.5
                    sp.region_3d.view_distance=6.6*scale
                    sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            b.ops.object.select_all(action='DESELECT')
            b.context.preferences.filepaths.save_version=0
            b.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)
            b.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_normals=True,export_texcoords=False)
        sc.render.filepath=str(OUT/(name+str(j)+'.png'))
        b.ops.render.render(write_still=True)

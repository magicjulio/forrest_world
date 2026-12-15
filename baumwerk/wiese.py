"""Aus dem Projektordner mit Blender -b -P baumwerk/wiese.py ausführen."""
import bpy as b
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector as V
from pathlib import Path
from random import Random

OUT=Path('.baumwerk/wiese').resolve()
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

def grass(base,s,layers=4):
    rng=Random(72)
    for count,h,r,w,colors in [
        (14,.83,2,.34,'048127 68aa10 148c25 87b920'),
        (12,1.42,1.62,.31,'149028 489e15 81bd1f 027425'),
        (9,2.1,1.13,.34,'148e23 62ae10 94c71c 057728'),
        (6,2.76,.49,.33,'319f22 92c322 047625')][4-layers:]:
        for j in range(count):
            a=tau*(j+.22)/count+h
            d=D(a);x=D(a+pi/2)
            H=h*rng.uniform(.85,1.09);R=r*rng.uniform(.87,1.08);W=w*rng.uniform(.8,1.18)
            curl=rng.uniform(-.32,.32)
            rings=[]
            for i,width in enumerate([.33,.79,.99,1,.91,.72,.44,.17,.012]):
                t=i/8
                c=V(base)+s*(Z*H*(t+.16*sin(pi*t)*r/2)+d*R*(.25+.75*t**1.72)+x*curl*t*t)
                side=D(a+pi/2+curl*t)
                normal=side.cross(Z*H+d*R*1.41*t).normalized()
                rings.append([c+s*W*width*(u*side+v*normal) for u,v in [(0,.33),(-.98,.025),(-1,-.04),(0,-.08),(1,-.04),(.98,.025)]])
            mesh('Grashalm',[ring[::-1] for ring in rings],rng.choice(colors.split()))

def mushroom():
    for scale,base in [(1,V((0,0,0))),(.33,V((-.54,-.35,0)))]:
        def prof(name,rows,col):
            loft(name,[(scale*z,base.x+scale*x,base.y,scale*r,scale*r) for z,x,r in rows],col,48)
        prof('Stiel',[(0,.59 if scale<1 else 0,.27),(.05,.4 if scale<1 else 0,.33),(.21,.17 if scale<1 else 0,.40),(.44,.05 if scale<1 else 0,.42),(.91,0,.32),(1.2,0,.31),(1.4,0,.36)],'f3c768')
        prof('Lamellenboden',[(1.12,0,.29),(1.15,0,.58),(1.23,0,.89),(1.34,0,1.04),(1.4,0,.99)],'ffae63')
        for j in range(32):
            d=D(j*tau/32)
            stroke('Lamelle',[base+scale*(d*r+Z*z) for r,z in [(.29,1.14),(.59,1.15),(.89,1.23),(1.04,1.35)]],[scale*t for t in [.009,.023,.027,.009]],'ffd48a')
        rows=[(1.25,0,.94),(1.32,0,1.068),(1.42,0,1.13),(1.54,0,1.14),(1.67,0,1.1),(1.83,0,1),(2.03,0,.82),(2.36,0,.54),(2.61,0,.295),(2.73,0,.13),(2.75,0,.04)]
        prof('Pilzhut',rows,'ff492a')
        for z,r,k,count,offset in [(1.48,1.134,.08,9,.21),(1.91,.928,.87,10,.06),(2.31,.58,.91,6,.45),(2.62,.28,1.6,3,.18)]:
            for j in range(count):
                d=D(tau*j/count+offset)
                w=.135+.026*sin(7*j+z)
                oval('Flocke',base+scale*(r*d+Z*z),(scale*w,scale*w*.88,scale*.038),'fff5c3',d+Z*k)
    grass((.42,-.33,0),.145)

def kitty():
    loft('Stamm',[(0,0,0,.37,.36),(.17,.04,0,.385,.37),(.44,.07,0,.35,.34),(.84,.04,0,.32,.32),(1.12,0,0,.28,.28)],'956633')
    stroke('Schwanz',[(-.21,0,.13),(-.39,0,.23),(-.51,0,.35),(-.53,0,.4)],[.083,.07,.051,.018],'875626')
    oval('Bauch',(.24,-.292,.395),(.112,.21,.046),'e8c591',V((.47,-1,0)))
    loft('Krone',[(.88,0,0,.13,.14),(.92,-.03,0,.51,.44),(1.02,-.04,0,.77,.69),(1.21,-.055,0,.99,.87),(1.49,-.07,0,1.13,.98),(1.84,-.09,0,1.18,1.02),(2.17,-.11,0,1.15,.995),(2.52,-.12,0,1.03,.88),(2.79,-.105,0,.81,.68),(2.98,-.08,0,.51,.43),(3.055,-.05,0,.16,.13)],'66ac1d',48)
    for sign in (-1,1):
        x=-.16+.78*sign
        top=3.48+sign*.09
        loft('Ohr',[(1.85,x*.66,0,.32,.32),(2.37,x,0,.46,.49),(2.83,x+.07*sign,0,.37,.36),(top-.29,x+.16*sign,0,.23,.22),(top-.09,x+.23*sign,0,.11,.115),(top,x+.28*sign,0,.018,.02)],'65ac1e')
    for s in (-1,1):
        oval('Schnauze',(.295+s*.158,-.93+s*.065,1.93),(.232,.27,.11),'b5e775',V((.34,-1,0)))
        for k in (-1,1):
            stroke('Schnurrhaar',[(.295+s*.31,-.99+s*.122,1.88+k*.055),(.295+s*.52,-1+s*.176,1.88+k*.083)],[.026,.004],'a26a34')
    oval('Nase',(.298,-1.005,2.12),(.225,.135,.082),'55922f',V((.34,-1,.16)))
    for a,z,r,depth,x in [(-2.31,1.84,1.18,1.02,-.09),(-1.85,1.84,1.18,1.02,-.09),(-1.88,2.52,1.03,.88,-.12),(1.25,2.17,1.15,.995,-.11),(2.5,1.84,1.18,1.02,-.09)]:
        for i in range(2):
            t=a+i*.085
            p=V((x+r*cos(t),depth*sin(t),z))
            stroke('Fellzeichnung',[p,p+Z*.09-D(t)*.005,p+Z*(.18-i*.052)-D(t)*.035],[.015,.018,.005],'538e21')

for name,build,height in [('Mushroom',mushroom,.24),('Kitty',kitty,1.85),('Flourishing Grass',lambda:grass((0,0,0),1),.43)]:
    b.ops.wm.read_factory_settings(use_empty=True)
    mats={}
    build()
    sc=b.context.scene
    verts=[v for obj in sc.objects for v in obj.data.vertices]
    low=min(v.co.z for v in verts)
    scale=height/(max(v.co.z for v in verts)-low)
    for v in verts:v.co=(v.co-low*Z)*scale
    b.ops.object.select_all(action='SELECT')
    b.context.view_layer.objects.active=sc.objects[0]
    b.ops.object.join()
    b.context.object.name=name
    b.ops.object.select_all(action='DESELECT')
    sc.world=b.data.worlds.new('Wiese')
    sc.world.color=(.49,.49,.49)
    for loc,power in [((-3,-4,6),430),((3,-2,4),240),((1,3,4),350)]:
        b.ops.object.light_add(type='AREA',location=V(loc)*scale)
        light=b.context.object
        light.data.energy=power*scale**2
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

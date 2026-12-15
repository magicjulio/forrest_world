"""bash .baumwerk/run -t 3 -P baumwerk/exoten.py -- 0 1 2"""
from pathlib import Path
import bpy
exec(Path("baumwerk/bauen.py").read_text().split("def make(idx)")[0])
OUT=Path("Modelle").resolve()
TEST=Path(".baumwerk/exoten").resolve()
TEST.mkdir(exist_ok=True,parents=True)

def sweep(rows,m,N=12):
    v=[]; f=[]; ms=[]
    for i,(p,x,y) in enumerate(rows):
        for j in range(N):
            a=tau*j/N
            v.append(p+x*cos(a)+y*sin(a))
            if i:
                k=(i-1)*N+j;l=(i-1)*N+(j+1)%N
                f.append((k,l,l+N,k+N))
                ms.append(m[i-1] if isinstance(m,list) else m)
    f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    add(v,f,ms+[ms[0],ms[-1]])

def oval(p,x,y,z,m,N=9):
    sweep([(p+z*sin(a),x*cos(a),y*cos(a)) for a in [-1.46,-.81,0,.81,1.46]],m,N)

X=D(0); Y=D(pi/2)
def katy():
    global group
    green=palette("235a2e 328437 409840 68b94a 8fce57 286a33")
    red=palette("c42a12 ec4825 ff6940 ff8054 ff9666 ffad74",.26)
    gold=palette("ffbc61 ffdf98",.36)
    group="Blattrosetten"
    for i in range(31):
        a=i*2.4; d=D(a); x=Z.cross(d); t=i/31
        p=Z*(.09+t*.35); L=U(1.48,1.83)-t*.6
        h=U(.02,.18)+t**1.5*.85
        rows=[]; vein=[]
        for j in range(21):
            u=j/20; w=(.05+sin(pi*u)**.54*(.59+.55*u))*(1+.064*sin(10*pi*u))*L*.235
            q=p+d*L*u+Z*(u*h+.21*sin(pi*u))
            rows.append((q,x*w,Z*(.24*w)))
            if 0<j<18: vein.append(q+Z*(.24*w))
        sweep(rows,green[r.choice([0,5,1,2] if t<.5 else [1,2,3,4])])
        tube(vein,[.014*(1-j/18) for j in range(17)],green[3],5)
    group="Stiele"
    tube([Z*0,Z*.75,Z*2.29],[.13,.076,.025],green[0])
    for i in range(12):
        a=i*2.4; d=D(a)
        R=(1.03 if i<6 else .74 if i<11 else .06)
        h=(U(.98,1.43) if i<6 else U(1.92,2.38) if i<11 else 2.56)
        p=d*R+Z*h
        group="Stiele"
        tube([Z*(h*.22),d*R*.68+Z*(h*.62),p],[.052,.038,.023],green[1])
        for j in range(15):
            e=D(j*2.4+a); n=(Z*(1-j/17)+e*sqrt(j/16)).normalized()
            q=p+n*U(.31,.38)
            group="Stiele"
            tube([p,q],[.022,.013],green[2],6)
            group="Blüten"
            x=Z.cross(n).normalized() if j else X
            y=n.cross(x)
            c=max(0,min(4,int(h*1.35+d.y*.6+U(-1.3,.8))))
            for k in range(8):
                A=k*pi/2+j+(.76 if k>3 else 0)
                l=x*cos(A)+y*sin(A); w=n.cross(l)
                v=(l*.166+n*.046 if k<4 else l*.095+n*.102)
                sweep([(q+v*t+n*(.024*t*t),w*s,n*(.26*s)) for t,s in
                       [(0,.011),(.48,.068),(.78,.069),(.95,.041),(1,.008)]],red[c+(k>3)],6)
            oval(q+n*.093,x*.034,y*.034,n*.035,r.choice(gold),6)

def coral():
    global group
    pink=palette("ee8b99 f6a3a6 ffb7af ffc9b8 ffe1d4",.3)
    blue=palette("534db8 4962cf 5476da 5e92e8 7ec1ef 9adafd",.29)
    gold=palette("ffb01c ffd138 ffe465 fff59b",.45)
    group="Muschel"
    for i in range(10):
        d=D(i*tau/10+.15); x=Z.cross(d)
        L=U(1.39,1.68)
        sweep([(d*t*L+Z*h,x*w,Z*s) for t,h,w,s in
               [(0,.11,.14,.11),(.17,.14,.23,.14),(.32,.33,.31,.16),(.5,.63,.4,.14),(.66,.79,.43,.11),(.82,.83,.38,.091),(.95,.77,.24,.065),(1,.71,.04,.025)]],
               [pink[k] for k in (0,0,1,2,2+i%2,3,4)],20)
    group="Korallenäste"
    def branch(points,width):
        pts=[V(p) for p in points]
        v=(pts[-1]-pts[-2]).normalized()
        pts.extend([pts[-1]+v*width*.4,pts[-1]+v*width*.61])
        tube(pts,[width*(1.15-.49*i/(len(pts)-3)) for i in range(len(pts)-2)]+[width*.49,width*.1],
             [blue[min(5,int(p.z*1.55))] for p in pts for _ in range(12)],12)
    branch([(0,0,.1),(0,0,.8),(-.17,.03,1.5),(-.54,.12,2.23),(-.63,.18,2.7),(-.61,.2,3.54)],.127)
    paths=[
    [(-.6,.19,2.77),(-.3,.14,2.87),(-.16,.13,3.07)],
    [(-.6,.19,3.14),(-.77,.25,3.28),(-.84,.27,3.44)],
    [(-.54,.12,2.23),(-.77,.07,2.33),(-.92,0,2.54)],
    [(0,0,.77),(-.45,-.1,1.25),(-.96,-.24,1.46),(-1.35,-.3,1.61),(-1.61,-.3,1.97),(-1.62,-.25,2.42)],
    [(-.96,-.24,1.46),(-.93,-.2,1.82),(-1,-.15,2.02)],
    [(-.46,-.1,1.26),(-.73,.02,1.12),(-.94,.09,1.1)],
    [(0,0,.72),(.09,.18,1.56),(.11,.29,2.27),(.29,.32,2.76),(.59,.36,2.97)],
    [(.11,.29,2.27),(-.06,.32,2.46),(-.11,.36,2.66)],
    [(.29,.32,2.76),(.28,.29,3.08)],
    [(0,0,.84),(.28,-.03,1.48),(.9,-.08,2.06),(1.28,-.08,2.54),(1.37,0,3.1)],
    [(.9,-.08,2.06),(.74,-.1,2.31),(.68,-.08,2.6)],
    [(1.28,-.08,2.54),(1.54,.03,2.77),(1.69,.06,2.96)],
    [(.66,-.06,1.84),(.94,-.11,1.77),(1.17,-.12,1.81)],
    [(0,0,.6),(.48,.18,.98),(1.05,.29,1.08),(1.43,.32,1.26),(1.56,.33,1.57)],
    [(1.05,.29,1.08),(.91,.27,1.24),(.84,.24,1.46)],
    [(1.37,.32,1.23),(1.51,.39,1.12),(1.7,.43,1.1)]]
    for path in paths: branch(path,.096 if len(path)>3 else .078)
    group="Seesterne"
    for x,y,z,s in [(-.61,.2,3.14,.44),(-1.59,-.3,2.03,.39),(-.25,.04,1.89,.32),(.31,.32,2.77,.26),(1.28,-.08,2.82,.36),(.69,-.08,1.88,.23),(1.53,.33,1.51,.31),(-.34,-.1,1.17,.24)]:
        n=V((U(-.46,.46),-1,U(.12,.48))).normalized()
        u=Z.cross(n).normalized(); v=n.cross(u); p=V((x,y,z))+n*.119
        pts=[p+n*s*.46,p-n*s*.46]; faces=[]; ms=[]
        angle=U(1.21,1.95)
        for k in range(10):
            a=angle+k*pi/5
            pts.append(p+(u*cos(a)+v*sin(a))*s*(.52 if k%2 else 1))
            j=k+2;l=(k+1)%10+2
            faces.extend([(0,j,l),(1,l,j)])
            ms.extend([gold[round(1.5+sin(a+.3)*1.25)],gold[1]])
        add(pts,faces,ms)

def rafflesia():
    global group
    green=palette("066632 0d843b 17983c 48b251")
    red=palette("8b181a ab2322 c22e2d d93b38 e34a41",.24)
    pink=palette("ff9494 ffaaa6 ffc3b7")
    brown=palette("491912 683008 864411 9b591a 39150b")
    group="Blattadern"
    for i in range(5):
        d=D(i*tau/5+.33); x=Z.cross(d)
        rows=[]; vein=[]
        for j in range(21):
            t=j/20; w=.36*sin(t*pi)**.84+.006
            p=d*(.37+1.66*t)+Z*(.068+.46*sin(pi*t)-.055*t)
            rows.append((p,x*w,Z*(.24*w)))
            vein.append(p+Z*(.24*w))
        sweep(rows,green[i%3])
        tube(vein,[.021-.02*j/20 for j in range(21)],green[3],6)
    group="Blütenhülle"
    for i in range(5):
        d=D(i*tau/5-pi/2); x=Z.cross(d)
        rows=[]
        for j in range(41):
            t=j/40; w=.835*sin(pi*t)**.52+.01
            p=d*(.22+1.34*t)+Z*(.245+.31*sin(pi*t)+.06*t)
            h=.27*sin(pi*t)**.46+.008
            rows.append((p,x*w,Z*h))
            if j in (14,22,29,35):
                for k in range(7):
                    a=(k-3)*.255+U(-.067,.067); b=sqrt(1-a*a)
                    q=p+x*w*a+Z*h*b
                    s=U(.054,.083)*(1-(j-14)*.033)
                    oval(q,(d-Z*(.8*-cos(pi*t)*b))*s,x*s*.72,Z*.017,r.choice(pink))
        sweep(rows,[red[min(4,1+j//11)] for j in range(40)],32)
    group="Blütenkessel"
    sweep([(Z*h,X*w,Y*w) for w,h in
           [(.49,0),(.68,.42),(.7,.82),(.658,.93),(.559,.996),(.517,.97),(.48,.86),(.36,.65)]],
           [brown[k] for k in (0,1,1,2,3,1,4)],64)
    oval(Z*.73,X*.39,Y*.39,Z*.15,pink[1],32)
    for i in range(56):
        p=D(i*2.4)*(.33*sqrt(i/56))+Z*(.864-.06*i/56)
        tube([p-Z*.05,p+Z*U(.045,.109)],[.056,.002],pink[i%3],7)

def finish(name,idx):
    floor=min(p.z for v,f,c in groups.values() for p in v)
    height=[.34,.72,.285][idx]
    scale=height/(max(p.z for v,f,c in groups.values() for p in v)-floor)
    for vs,_,_ in groups.values():
        for p in vs:
            p.z-=floor
            p*=scale
    target=Z*height*.5
    scale*=1.02
    tilt=[3,2.1,5.6][idx]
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
        if label!="Seesterne":
            mesh.polygons.foreach_set('use_smooth',[True]*len(f))
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.42,.43,.5)
    for pos,power in [((-3,-5,7),180),((3,1,6),130),((4,-4,3),107)]:
        bpy.ops.object.light_add(type='AREA',location=V(pos)*scale)
        o=bpy.context.object
        o.data.energy=power*scale**2
        o.data.shape='DISK'
        o.data.size=5*scale
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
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
            sp.region_3d.view_location=target
            sp.region_3d.view_distance=6.6*scale
            sp.region_3d.view_rotation=V((0,1,-tilt/10)).to_track_quat('-Z','Y')
    cam.location=target+V((0,-10,tilt))*scale
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(name+'.blend')))
    for m in bpy.data.materials:m.use_backface_culling=False
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',export_cameras=False,export_lights=False,export_normals=True,export_texcoords=False)
    sc=bpy.context.scene
    sc.cycles.samples=4
    sc.render.resolution_percentage=26
    for j,loc in enumerate([target+V((0,-10,tilt))*scale,target+V((7,7,5))*scale]):
        sc.camera.location=loc
        sc.camera.rotation_euler=(target-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(TEST/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)


for i in map(int,sys.argv[sys.argv.index('--')+1:]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    r.seed(913+i)
    (katy,coral,rafflesia)[i]()
    finish(['Flaming Katy','Star Coral','Rafflesia'][i],i)

"""Generate Forest illustrations as rotationally complete Blender models.
Run from project root: bash .baumwerk/run -t 2 -P baumwerk/tropen.py -- 0 1 2
"""
from math import *
from pathlib import Path
import bpy, random, sys
from mathutils import Vector as V
Z=V((0,0,1))
U=random.uniform
pick=random.choice
def D(a):return V((cos(a),sin(a),0))
def mat(h,em=.17,rough=.77):
    key=h,em,rough
    if key not in mats:
        m=bpy.data.materials.new(h)
        m.use_nodes=True
        m.diffuse_color=c=tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',c),('Roughness',rough),('Emission Color',c),('Emission Strength',em)]:
            p.inputs[k].default_value=v
        mats[key]=m
    return mats[key]

def add(name,v,f,colors,smooth=True):
    points,faces,materials,shading=groups.setdefault(name,([],[],[],[]))
    n=len(points)
    points.extend(v)
    faces.extend(tuple(n+i for i in face) for face in f)
    materials.extend(colors if isinstance(colors,list) else [colors]*len(f))
    shading.extend([smooth]*len(f))

def grid(name,rows,cols,fn,color,loop=True,caps=True,smooth=True):
    v=[fn(i/(rows-1),tau*j/cols if loop else j/(cols-1)) for i in range(rows) for j in range(cols)]
    f=[];cs=[]
    for i in range(rows-1):
        for j in range(cols if loop else cols-1):
            k=i*cols+j;l=i*cols+(j+1)%cols
            f.append((k,l,l+cols,k+cols))
            cs.append(color((i+.5)/(rows-1),tau*(j+.5)/cols if loop else (j+.5)/(cols-1)) if callable(color) else color)
    if caps and loop:
        f.extend([tuple(reversed(range(cols))),tuple(range(len(v)-cols,len(v)))])
        cs.extend([cs[0],cs[-1]])
    add(name,v,f,cs,smooth)

def tube(name,points,radii,m,n=10):
    path=list(map(V,points))
    frames=[]
    x=(path[1]-path[0]).orthogonal().normalized()
    for i,p in enumerate(path):
        d=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        y=d.cross(x).normalized();x=y.cross(d).normalized()
        frames.append((x,y))
    def coord(t,a):
        i=round(t*(len(path)-1));x,y=frames[i]
        return path[i]+radii[i]*(x*cos(a)+y*sin(a))
    grid(name,len(path),n,coord,m)
def ball(name,p,r,m,n=16):
    x,y,z=r
    def coord(t,a):
        b=pi*(.996*t-.498)
        return p+V((x*cos(a)*cos(b),y*sin(a)*cos(b),z*sin(b)))
    grid(name,n//2+1,n,coord,m)
def bez(a,b,c,t):return a*(1-t)**2+2*t*(1-t)*b+c*t*t
def curve(name,path,radii,m):
    points=[]
    for j in range(len(path)-1):
        p0,p1,p2,p3=[V(path[max(0,min(i,len(path)-1))]) for i in [j-1,j,j+1,j+2]]
        for k in range(4):
            t=k/4
            points.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    points.append(V(path[-1]))
    tube(name,points,[radii[i//4]*(1-(i%4)/4)+radii[min(i//4+1,len(path)-1)]*(i%4)/4 for i in range(len(points))],m,12)

def palm():
    trunk='Blattnarben und Stamm'
    for i in range(6):
        h=.46*i;w=.195-.009*i
        def coord(t,a):
            z=h+t*.525
            rad=w+.014*t+.012*t**5+.006*sin(a*4)
            return V((.04-.09*(z/2.8)**2,0,z))+rad*D(a)+Z*(.023*sin(a+.65*i)*min(1,z*4))
        grid(trunk,9,24,coord,mat(['793e0c','733c0c','7d430f','854918','90531d','995f2c'][i],.29))
        for j in range(7):
            a=U(-pi,pi) if j>=2 else U(-1.1,-.53);t=U(.17,.55);length=U(.10,.29)
            tube('Rindenzeichnung',[coord(t+u*length,a)+D(a)*.001 for u in [0,.24,.8,1]],[.003,.009,.009,.002],mat('b3793e'),6)
    ball('Kronenansatz',V((-.04,0,2.69)),(.32,.33,.23),mat('32601b'))
    # Upper and lower whorls. Each frond is a folded, saw-edged lamina.
    fronds=[(0,1.39,2.51,.85),(.6,1.5,2.89,.57),(1.2,1.16,2.47,.72),(2.12,1.09,3.35,.4),(2.52,1.41,2.93,.61),(pi,1.25,2.59,.66),
            (-2.85,1.26,1.99,1.04),(-2.28,1.00,1.8,1.1),(-1.92,1.03,1.8,1.08),(-.98,1.18,1.77,1.08),(-.45,1.13,1.72,1.08)]
    for k,(a,r,end,bend) in enumerate(fronds):
        d=D(a);s=D(a+pi/2);sw=U(-.08,.08)
        start=V((-.055,0,2.77 if k<6 else 2.71))
        def leaf(t,b):
            edge=2*b-1
            q=start+d*r*t+Z*((end-start.z)*t+bend*t*(1-t)*2.18)+s*sw*sin(t*pi)
            w=(.215 if k<6 else .252)*(.02+sin(pi*t)**.82)
            serrate=(round(t*36)%3==1 and .18<t<.92)
            return q+s*edge*w*(.83 if serrate and abs(edge)>.99 else 1)-Z*(abs(edge)*w*(.86+.25*sin(k)))-d*(.038 if serrate and abs(edge)>.99 else 0)
        bright=mat(pick(['77b424','74ad23','699e1f']),.22)
        low=mat(pick(['477f17','4e861e','548923']),.23)
        grid('Palmenwedel',37,5,leaf,lambda t,b: bright if (b>.5)==(cos(a)>0) else low,False)
        tube('Mittelrippen',[leaf(j/18,.5) for j in range(19)],[.017*(1-j/19) for j in range(19)],mat('699926'),6)

def baobab():
    bark=mat('b9a489',.27)
    def axis(t):return V((.055*(1-t),0,2.26*t))
    def surf(t,a):
        width=.68-.208*t+.043*sin(pi*t)+.014*cos(4*a+t)+.021*sin(3*a-t)
        return axis(t)+D(a)*width
    grid('Flaschenstamm',25,48,surf,bark)
    for i in range(19):
        t=.092+.06*i
        a=[-1.6,-.73,-2.16,-1.62,-2.41,-1.07,-2,-.66,-1.56,-2.16,-.76,-1.87][i%12] if i<12 else U(.25,2.89)
        arc=U(.37,.95) if i not in (0,3,8) else 1.17
        def groove(u,v):
            angle=a+(u-.5)*arc*2
            h=t+.034*(u-.5)-.027*sin(pi*u)+(.013*v-.0065)*sin(pi*u)**.7
            return surf(h,angle)+D(angle)*(.003+.007*sin(pi*v)*sin(pi*u))
        grid('Rindenfurchen',17,3,groove,lambda u,v:mat('766650') if v<.5 else mat('95836d'),False)
    ball('Flaschenstamm',V((0,0,2.18)),(.465,.456,.218),bark,28)
    branches=[
        ((0,0,1.86),(-.38,0,2.2),(-.79,0,2.29),(-1.1,0,2.69)),
        ((0,.17,1.98),(-.45,.36,2.13),(-.83,.47,2.1),(-1.25,.48,2.32)),
        ((.04,0,1.97),(.43,0,2.26),(.88,-.02,2.4),(1.21,-.04,2.51)),
        ((.12,.1,1.94),(.55,.36,2.07),(.97,.43,2.06),(1.3,.44,2.38)),
        ((-.1,0,1.98),(-.18,-.22,2.36),(-.39,-.31,2.66),(-.42,-.31,2.85)),
        ((.07,-.18,2.04),(.13,-.32,2.43),(.27,-.32,2.64),(.58,-.26,2.78)),
        ((.05,.14,2.02),(.12,.25,2.4),(.05,.33,2.65),(.26,.41,2.96))]
    for j,path in enumerate(branches):
        curve('Kronenäste',path,[.27,.146,.086,.038],bark)
        p=V(path[2]);d=V(path[3])-p
        curve('Zweige',[p,p+d*.54+V((.15,.095,.03)),p+d+V((.15,.12,.025))],[.067,.046,.017],bark)
    leaves=[mat(c,.24) for c in ('006637','007338','00893a','149c38','30a933','61b926','94c51a')]
    def cloud(x,y,z,w,depth,h,pale):
        center=V((x,y,z));phase=U(0,6)
        def shade(t,a):
            low=1.5+1.6*sin(pi*(t-.5))+.55*cos(a)+.21*sin(4*a+phase)
            return leaves[max(0,min(6,round(low+pale)))]
        def xyz(t,a):
            lat=pi*(t-.5)*.995
            b=cos(lat)**1.4*(1+.045*cos(7*a+phase)+.045*sin(5*a))
            return center+V((w*b*cos(a),depth*b*sin(a),h*(sin(lat)+.047*cos(a*8+phase)*cos(lat))))
        grid('Grüne Kronen',20,48,xyz,shade)
        for k in range(10):
            a=tau*k/10
            ball('Laubpolster',xyz(.425,a)-.055*D(a),(.19*w,.22*depth,.21*h),shade(.404,a))
        for k in range(7):
            a=k*2.4;u=.54+U(.03,.24)
            tube('Blattzeichnung',[xyz(u+.045*t-.022*sin(t*pi),a+t*.62)+D(a+t*.62)*.009 for t in (0,.2,.4,.6,.8,1)],[.002,.016,.018,.021,.014,.002],leaves[max(0,leaves.index(shade(u,a)) - 2)],7)
    cloud(-1.18,.5,2.18,.59,.63,.3,.2)
    cloud(-.14,.33,2.91,.96,.78,.53,.2)
    cloud(.46,.13,3.03,.82,.71,.42,.8)
    cloud(-.99,-.21,2.87,.746,.65,.36,2.4)
    cloud(1.19,-.12,2.59,.695,.63,.349,2.5)
def sundae():
    cocoa=mat('603925');cocoa_hi=mat('71462d');caramel=mat('c88a52');caramel_hi=mat('dfa764')
    lemon=mat('fbeacb',.26);cream=mat('fff0db',.25);vanilla=mat('ffe1b9',.24)
    sauce=mat('714426',.19,.47);wafer=mat('d8a466');wafer_hi=mat('ecc082')
    def waffle(label,fn,base,rib,count,rise,width):
        grid(label,24,64,fn,base)
        for k in range(count):
            for d in (-1,1):
                line=[fn(.015+.985*t/28,k*tau/count+d*rise*t/28) for t in range(29)]
                tube(label+' · Rauten',line,[width]*len(line),rib,6)
    def trunk(t,a):
        return D(a)*(.394+(.248+.053*sin(5*a))*(1-t)**3)+Z*(1.235*t)
    waffle('Schokowaffel',trunk,cocoa,cocoa_hi,7,2.28,.013)
    # The curled wafer tucked under the left-hand scoop.
    def croissant(t,a):
        center=V((-.9-.124*sin(pi*t),-.047,.388+.96*t))
        return center+D(a)*(.18+.21*sin(pi*t)**.73+.024*cos(5*a+11*t))
    waffle('Hörnchen',croissant,caramel,caramel_hi,5,3.54,.02)
    # Thick shells with an undulating lower edge, rounded over the poured icing.
    def icing(label,center,r,h,depth,m,phase,peaks,amplitude,tilt):
        def surface(t,a):
            wave=.25*sin(3*a+phase)+.44*sin(peaks*a-phase)+.28*sin((peaks-2)*a+phase)+.18*cos((peaks*2)*a)
            drip=(.5+.5*cos(a*peaks+phase))**6
            boundary=depth+amplitude*(wave-.47*drip)
            lat=boundary+(pi*.5-.004-boundary)*t
            radius=r*cos(lat)*(1+.036*sin(5*a+phase)+.025*cos(8*a-phase))
            return center+D(a)*radius+Z*(h*sin(lat)+tilt*radius*cos(a))
        def shell(t,a):
            if t>.2:return surface((t-.2)/.8,a)
            u=t/.2
            return surface(0,a)-D(a)*(.026+.19*(1-u)**1.37)+Z*(.14*(1-u)**2-.032*sin(pi*u))
        grid(label,31,128,shell,m)
        return surface
    ball('Vanillekern',Z*1.77,(1.289,1.279,.88),vanilla,42)
    for k in range(12):
        a=tau*k/12
        ball('Vanillekern',D(a)*1.01+Z*(1.562+.13*sin(3*a)),(.406,.409,.402),vanilla,20)
    icing('Karamellsauce',Z*1.993,1.467,1.014,-.49,caramel,.9,9,.26,-.125)
    one=icing('Vanilleeis',Z*2,1.487,1.014,-.35,lemon,.9,9,.26,-.125)
    icing('Karamellsauce',Z*2.562,1.178,.908,-.37,caramel,2.6,8,.302,.061)
    two=icing('Vanilleeis',Z*2.57,1.197,.908,-.22,cream,2.6,8,.302,.061)
    icing('Schokoladensauce',Z*2.664,1.229,.921,.326,sauce,2.6,8,.35,-.054)
    def rim(t,a):
        return D(a)*(.498+.236*t)+Z*(3.125+.411*t+(.077*cos(5*a)+.035*sin(a))*t**2-.09*t*cos(a))
    waffle('Waffelkrone',rim,wafer,wafer_hi,12,.62,.009)
    tube('Waffelkrone',[rim(1,j*tau/96) for j in range(97)],[.016]*97,wafer_hi,6)
    for p,r in [((.18,.03,3.513),(.523,.434,.246)),((.24,0,3.69),(.375,.32,.187)),((.21,0,3.836),(.213,.19,.162))]:
        ball('Sahnehäubchen',V(p),r,cream,26)
    curve('Sahnehäubchen',[(.23,0,3.77),(.21,0,3.943),(.115,0,4.005)],[.16,.104,.01],cream)
    cherry=V((-.194,-.026,3.67))
    ball('Kirsche',cherry,(.263,.24,.247),mat('d23c43',.19,.35),32)
    curve('Kirschstiel',[(-.245,-.105,3.84),(-.342,-.1,3.978),(-.369,-.085,4.096),(-.34,-.065,4.205)],[.026,.022,.021,.022],mat('913b29'))
    sprinkles=[mat(c,.2,.4) for c in ('f85b62','e88706','ffcf13','7a4b29')]
    def sprinkle(p,d,m):
        d=d.normalized()
        tube('Zuckerstreusel',[p+d*x for x in (-.059,-.053,-.037,.037,.053,.059)],[.001,.016,.024,.024,.016,.001],m,8)
    for fn,count in [(one,23),(two,17)]:
        for i in range(count):
            a=tau*i/count
            t=U(.11,.34)
            pt=fn(t,a)
            h=(fn(t,a+.0001)-pt).normalized()
            v=(fn(t+.0001,a)-pt).normalized()
            sprinkle(pt+h.cross(v)*.014,h+U(-1.6,1.6)*v,pick(sprinkles))
    for k in range(4):
        sprinkle(V(((.21,.43,.545,.117)[k],(-.205,-.265,-.298,-.345)[k],(3.926,3.81,3.661,3.737)[k])),V((.6,0,U(-1,1))),sprinkles[k])
    for k in range(17):
        a=tau*k/17
        sprinkle(D(a)*U(.77,1.32)+Z*.025,D(U(0,tau)),pick(sprinkles))
def build(i):
    global groups,mats
    random.seed(874+i)
    groups={};mats={}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name=['Sundae Tree','Coconut Tree','Baobab'][i]
    (sundae,palm,baobab)[i]()
    sc=bpy.context.scene
    for label,(v,f,materials,shading) in groups.items():
        mesh=bpy.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
        assert not mesh.validate(),label
        obj=bpy.data.objects.new(label,mesh);sc.collection.objects.link(obj)
        idx={m:j for j,m in enumerate(dict.fromkeys(materials))}
        for m in idx:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',[idx[m] for m in materials])
        mesh.polygons.foreach_set('use_smooth',shading)
    sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.43,.44,.49)
    for pos,power in [((-4,-5,7),270),((3,1,6),215),((4,-4,3),102)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=5
        o.rotation_euler=(Z*2-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add();cam=sc.camera=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.8
    sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
    sc.render.resolution_x=sc.render.resolution_y=1440;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
            sp.region_3d.view_location=Z*1.95;sp.region_3d.view_distance=6.6;sp.region_3d.view_rotation=V((0,1,-.18)).to_track_quat('-Z','Y')
    cam.location=V((0,-10,3.54));cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT');bpy.context.preferences.filepaths.save_version=0
    base=(Path('Modelle')/name).resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(base.with_suffix('.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(base.with_suffix('.glb')),export_format='GLB',export_cameras=False,export_lights=False,export_normals=False,export_texcoords=False)
    sc.render.resolution_percentage=34;sc.cycles.samples=4
    for v in range(2):
        if v:
            cam.location=(6,8,5);cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(Path(f'.baumwerk/tropen/test{i}{v}.png').resolve());bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    Path('.baumwerk/tropen').mkdir(parents=True,exist_ok=True)
    for i in map(int,sys.argv[sys.argv.index('--')+1:]):build(i)

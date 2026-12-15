"""bash .baumwerk/run -t 3 -P baumwerk/einhorn.py -- Modelle"""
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

from math import sqrt
import random
def monstera():
    for k,(pos,direction,L,c,v) in enumerate([
        ((-47,-35,223),(-.42,-.45,-.78),212,'246050','3a816c'),
        ((33,-70,240),(.4,-.54,-.74),184,'58c8a9','7ce1c0'),
        ((56,34,217),(.91,.03,-.39),123,'34967d','58ab8e'),
        ((-10,52,239),(-.52,.68,-.52),180,'30775d','54a886'),
        ((23,43,264),(.52,.79,-.36),126,'4bae8a','72cca7'),
        ((-32,-7,309),(-.71,-.54,-.48),144,'41aa8a','61c6a5'),
        ((47,-4,288),(.8,-.4,-.42),105,'55c2a2','77ddbd')]):
        p=V(pos)
        a=radial(k*2.4)*14
        sweep('Blattstiele',[a,a+Z*45,p*.62+Z*37,p],[12,11,8,7],'306e59' if k%2 else '285746')
        d=V(direction).normalized()
        n=V((0,-1,.49)) if k in [0,1,5,6] else Z
        u=n.cross(d).normalized()
        n=d.cross(u)
        points,faces,cols=groups.setdefault('Fensterblätter',([],[],[]))
        offset=len(points)
        for i in range(25):
            t=i/24
            for j in range(-12,13):
                x=j/12
                width=.48*sqrt(max(.001,1-((t-.38)/.63)**2))*(1-.84*t**5)
                h=t-.159*sin(abs(x)*pi)*max(0,1-t*4)+(.05*abs(x)+x*x*.11)*(1-t**4)
                points.append(p+L*(d*h+u*x*width+n*(.136*sin(pi*t)-.096*x*x*(1-t**5)+.016*cos(x*pi*2))))
        for i in range(24):
            for j in range(-12,12):
                if (i==6 and j<-6 or i==8 and j>=6 or i==15 and j>=7 or i==17 and j<-7 or
                    k in [0,1,3,5] and 10<=i<13 and -8<=j<-4):continue
                q=offset+i*25+j+12
                faces.append((q,q+25,q+26,q+1))
                cols.append(v if j in [-1,0] or i in [3,9,15] and abs(j)<11 else c)

    # Smooth the edges of the natural openings without closing them.
    edges=set()
    used=set()
    for f in faces:
        used.update(f)
        for i,j in zip(f,f[1:]+f[:1]):
            if (j,i) in edges: edges.remove((j,i))
            else: edges.add((i,j))
    left=dict(edges)
    right={j:i for i,j in edges}
    for _ in range(3):
        points[:]=[p*.5+.25*(points[left[i]]+points[right[i]]) if i in left else p for i,p in enumerate(points)]
    remap={i:j for j,i in enumerate(sorted(used))}
    points[:]=[points[i] for i in remap]
    faces[:]=[tuple(remap[i] for i in f) for f in faces]

def mum():
    random.seed(140)
    for i in range(16):
        d=radial(i*2.4)
        l=random.uniform(155,202)
        h=random.uniform(14,32) if i%2 else random.uniform(60,98)
        u=Z.cross(d)
        w=random.uniform(33,50)
        col=['134839','145441','1c634b','23755a'][i%4]
        path=[]
        rows=[]
        for j,r in enumerate([.03,.39,.66,.88,.68,.99,.76,1,.62,.75,.45,.5,.18,.015]):
            t=j/13
            p=d*l*t+Z*(7+(h-7)*t+31*sin(pi*t))
            path.append(p)
            rows.append([p+u*(x*w*r)+Z*(y*r) for x,y in [(0,-3),(.64,-5),(1,-7),(.64,-2),(0,2),(-.64,-2),(-1,-7),(-.64,-5)]])
        loft('Gezähntes Laub',rows,col)
        sweep('Mittelrippen',[p+Z*1.6 for p in path],[2.5-j*.18 for j in range(14)],'458259',.6,u,6)
    for center,axis,scale in [((0,60,137),(0,-.28,1),.98),((-111,44,86),(-.65,.21,1),.81),
                  ((105,50,79),(.62,.42,1),.75),((-69,-12,105),(-.4,-.56,1),.86),
                  ((65,-9,100),(.45,-.5,1),.86),((0,-86,71),(0,-.81,1),1)]:
        c=V(center)
        n=V(axis).normalized()
        u=n.cross(X).normalized()
        v=n.cross(u)
        sweep('Stiele',[Z*0,c*.52,c-n*16,c],[11,7,9,17],'36725b')
        for layer,(count,points,w) in enumerate([
            (12,[(0,0),(26,-5),(54,-7),(74,-1),(83,14),(83,26),(77,34),(71,35)],10),
            (10,[(0,0),(27,1),(45,8),(56,21),(56,37),(51,48),(42,52),(37,50)],11),
            (11,[(0,0),(22,7),(33,19),(37,34),(33,47),(26,54),(19,54),(16,51)],11),
            (9,[(0,0),(12,10),(21,26),(22,42),(18,54),(12,59),(9,58),(8,56)],9),
            (6,[(0,0),(6,20),(9,35),(10,48),(8,57),(5,62),(3,62),(2,61)],6)]):
            for i in range(count):
                a=tau*i/count+layer*2.14
                d=u*cos(a)+v*sin(a)
                length=random.uniform(.87,1.08)*scale
                path=[c+length*(d*r+n*h) for r,h in points]
                colors=['ef8c20','ffa12e','ffb540','ffac32','ffbf49','ffd575','ffe39a']
                if layer<2: colors=colors[1:]+['ffeb9c']
                sweep('Locken' if layer<2 else 'Blütenherzen',path,[w*scale*r for r in [.33,.47,.69,.89,1,1,.73,.11]],colors,.37,n.cross(d),8)

def oval(label,p,size,col):
    x,y,z=size
    rows=[]
    for i in range(13):
        a=(i/12-.5)*3.11
        rows.append([V(p)+V((x*cos(t)*cos(a),y*sin(t)*cos(a),z*sin(a))) for t in (tau*j/20 for j in range(20))])
    loft(label,rows,col)

def unicorn():
    cloud=['bcb2fe','c9c1ff','d4cfff','dbd8ff','e9e1ff','f1e4ff','f7e9fd','ffe7f1','ffebeb','fff0ee','fff3ed','fff3ed']
    oval('Wolken',(0,0,49),(168,113,49),cloud)
    for i in range(16):
        a=tau*i/16
        oval('Wolken',(144*cos(a),92*sin(a),42+9*sin(5*a)),(40+6*sin(3*a),42,32+4*cos(4*a)),cloud)
    for i in range(7):
        a=tau*i/7
        oval('Wolken',(92*cos(a),58*sin(a),74),(51,48,37),cloud)
    for i,(base,tip,n,sz) in enumerate([
        ((-74,33,66),(-47,39,252),(-.32,-.4,1),1),
        ((129,26,60),(128,38,227),(.13,-.39,1),.85),
        ((-115,-23,54),(-142,-26,182),(-.65,-.44,1),.47)]):
        p=V(tip)
        n=V(n).normalized()
        u=n.cross(Y).normalized()
        v=n.cross(u)
        sweep('Stiele',[V(base),V(base).lerp(p,.45),p-n*28,p,p+n*9],[8,6,6,15*sz,24*sz],'749deb')
        for j in range(7):
            a=tau*j/7
            d=u*cos(a)+v*sin(a)
            sweep('Blüten',[p+sz*(d*r+n*h) for r,h in [(0,0),(20,6),(40,16),(55,30),(63,41),(65,47),(63,49)]],
                [sz*w for w in [7,18,26,29,25,16,2]],['ff90ae','ff9cae','ffa5ab','ffb0ac','ffbdb4','ffc4ba'] if not i else ['e679be','f58dca','ff9bd0','ffa3d8','ffafe0','ffbbe3'],.41,n.cross(d))
            if i<2:
                q=p+sz*(d*27+n*(55+9*sin(3*a)))
                sweep('Staubfäden',[p,p+n*31*sz+d*10,q],[1.8,1.5,1.4],'6388db')
                oval('Staubbeutel',q,(3.4,3.4,4),'7f9afa')
    for x,y,z,dx in [(-83,33,71,-48),(-34,55,71,60),(114,4,70,-66),(-116,-35,63,-38),(162,0,44,37),(85,-60,54,10),(24,75,72,61)]:
        h=155 if abs(dx)>=46 else 74
        sweep('Azurblätter',[V((x+dx*r,y,z+h*t)) for r,t in [(0,0),(0,.33),(.04,.59),(.14,.79),(.34,.95),(.6,1),(.85,1),(1,.96)]],
            [w*min(1,h/132) for w in [13,15,14,12,8,5,3,.4]],['5279db','628dea','6d9af3','72a1fc','7caafa','88b4ff','98beff'],.57)
    cream='fff6ed'
    oval('Körper',(-1,-51,98),(75,43,44),['c6d3ff','d6deff','e1e6ff','e7eaff','ebecff','eeefff','f5f3ff','fff6ff']+[cream]*4)
    sweep('Hals',[V(p) for p in [(36,-49,88),(44,-49,111),(54,-49,138),(59,-49,161)]],[39,34,25,24],cream,n=22)
    oval('Kopf',(64,-49,162),(35,28,30),cream)
    oval('Kopf',(83,-49,150),(24,21,21),cream)
    oval('Nase',(95,-49,143),(17,20,16),'ffa3b2')
    for s in [-1,1]:
        sweep('Ohren',[V((58-x,-49+s*y,179+z)) for x,y,z in [(0,19,0),(3,26,10),(10,30,21),(14,32,28)]],[9,10,7,.45],cream,.57)
        sweep('Augen',[V((x,-49+s*y,z)) for x,y,z in [(68,27.8,164),(72,27.3,161),(77,26,160),(82,24,161),(85,22,163)]],[.25,.84,.96,.8,.2],'704d76',n=6)
    sweep('Horn',[V((83+3.1*i,-49,178+2.7*i)) for i in range(9)],[8,7.1,6.1,5,4,3,2,1.2,.23],['b0c1ff','c6d7ff','c4bfff','dfddff','e3e3ff','eae9ff','fffafa','fffbfe'])
    for j,col in enumerate(['ed75ac','ff8bb5','ffa4b6']):
        sweep('Mähne',[V((x,-48-7*j,z+5*j)) for x,z in [(-43,126),(-28,132),(4,127),(24,137),(28,163),(36,178),(55,184),(68,181),(70,170),(62,163)]],
          [1,9,13,16,15,14,13,11,7,.4],col,.81,Y)
        sweep('Schweif',[V((x,y-j*5,z+10*j)) for x,y,z in [(-57,-56,90),(-74,-66,78),(-69,-87,63),(-45,-105,58),(-13,-112,62),(15,-115,69),(36,-114,65),(53,-110,53),(68,-105,54)]],
          [7,9,12,14,12,10,7,5,.5],col,.8,Y)

temp=Path('.baumwerk/einhorn').resolve()
temp.mkdir(exist_ok=True)
output=Path(sys.argv[-1]).resolve() if '--' in sys.argv else temp
for idx,(name,model) in enumerate([('Unicorn Tree',unicorn),('Monstera',monstera),('Incurved Chrysanthemum',mum)]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    model()
    scene=bpy.context.scene
    height=json.loads(Path('tree_sizes.json').read_text())[name]
    coords=[p.z for points,_,_ in groups.values() for p in points]
    low=min(coords)
    scale=height/(max(coords)-low)
    materials={}
    for label,(points,faces,colors) in groups.items():
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata([(p-Z*low)*scale for p in points],[],faces)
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
    cam.data.ortho_scale=height*[1.42,1.33,2.1][idx]
    cam.data.clip_start=.001
    def camera(pos):
        cam.location=center+V(pos)*height
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    camera((0,-3,[.78,.74,1.32][idx]))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.region_3d.view_location=center
            sp.region_3d.view_distance=height*1.8
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    scene.render.engine='CYCLES'
    scene.cycles.samples=4
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.render.resolution_x=scene.render.resolution_y=1200
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output/(name+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(output/(name+'.glb')),export_normals=True)
    scene.render.resolution_percentage=30
    for j in range(2):
        if j: camera((2,3,1))
        scene.render.filepath=str(temp/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

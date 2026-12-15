import bpy as b, os, random as r, sys
from math import *
from mathutils import Vector as V
U=r.uniform
Z=V((0,0,1))
def D(a):return V((cos(a),sin(a),0))
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def palette(s,e=.16):
 out=[]
 for h in s.split():
  m=b.data.materials.new(h);m.diffuse_color=c=color(h);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF')
  for k,v in [('Base Color',c),('Roughness',.69),('Emission Color',c),('Emission Strength',e)]:p.inputs[k].default_value=v
  out.append(m)
 return out
def add(points,faces,m):
 v,f,ms=groups.setdefault(group,([],[],[]));n=len(v);v.extend(points)
 for i,t in enumerate(faces):
  f.append(tuple(j+n for j in t));ms.append(m[i%len(m)] if isinstance(m,list) else m)
def tube(path,rad,m,N=8):
 path=list(map(V,path));v=[];f=[];x=V((1,0,0))
 for i,p in enumerate(path):
  z=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
  if i==0 and p.z==0:z=Z
  if abs(x.dot(z))>.98:x=z.orthogonal()
  y=z.cross(x).normalized();x=y.cross(z)
  for j in range(N):
   a=tau*j/N;v.append(p+rad[i]*(x*cos(a)+y*sin(a)))
   if i:
    k=(i-1)*N+j;l=(i-1)*N+(j+1)%N;f.append((k,l,l+N,k+N))
 f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 add(v,f,m)
def ball(p,s,m):
 x,y,z=s;v=[];f=[]
 for i in range(7):
  a=pi*(i/6-.5)
  for j in range(10):
   d=D(tau*j/10);v.append(p+V((x*d.x*cos(a),y*d.y*cos(a),z*sin(a))))
   if i:
    k=(i-1)*10+j;l=(i-1)*10+(j+1)%10;f.append((k,l,l+10,k+10))
 add(v,f,m)
def petal(p,d,w,m,bend=.0,roll=0):
 x=Z.cross(d).normalized();n=d.normalized().cross(x);x=x*cos(roll)+n*sin(roll);n=d.normalized().cross(x)
 v=[];f=[]
 for i,width in enumerate([.045,.64,.98,1,.7,.035]):
  t=i/5;c=p+d*t+Z*(bend*sin(t*pi))
  v.extend([c-x*w*width,c+n*w*width*.33,c+x*w*width])
  if i:
   k=i*3;f.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
 add(v,f,m)
def crystal(p,v,w,m,tilt=0):
 x=Z.cross(v).normalized();n=v.normalized().cross(x)
 x=x*cos(tilt)+n*sin(tilt);n=v.normalized().cross(x)
 f=[];pts=[]
 for i,h in enumerate([.09,.6,.87,1,1,.96,.8,.54,.055]):
  t=i/8
  center=p+v*t+Z*.047*sin(pi*t)
  for j in range(8):
   a=tau*j/8
   pts.append(center+w*h*(x*cos(a)+n*.32*sin(a)))
   if i:
    k=(i-1)*8+j;l=(i-1)*8+(j+1)%8;f.append((k,l,l+8,k+8))
 f.extend([tuple(reversed(range(8))),tuple(range(64,72))]);add(pts,f,m)
from pathlib import Path
TEMP=Path.cwd()/'.baumwerk/blumen'
TEMP.mkdir(exist_ok=True)
NAMES=['Lotus','Lavender','Carnation']
def bloom(p,n,size,mats,frill=False,bud=False):
 x=V((1,0,0));y=n.cross(x).normalized();x=y.cross(n)
 for layer in range(4 if frill else 3):
  count=(12-2*layer if frill else 8-layer)
  for j in range(count):
   a=tau*j/count+layer*.51
   d=x*cos(a)+y*sin(a);s=n.cross(d)
   v=[];f=[];N=10 if frill else 6
   h=U(.93,1.05)
   for k in range(7):
    t=k/6
    for i in range(N+1):
     u=2*i/N-1
     if frill:
      wave=.075*cos(u*8+a)*t*t
      length=(1-.235*layer)*t**1.5
      rise=(.34+.20*layer)*sin(t*pi*.72)+wave
      width=.38*t**1.3*(1-.12*layer)
      if k==6:
       length+=.07*(i%2);rise+=.065*(i%2)
     else:
      length=(.24*sin(pi*t)+.06*t if bud else (1-.32*layer)*t+.12*sin(pi*t))
      rise=(.98 if bud else .38+.24*layer)*t**1.65+.09*u*u*sin(pi*t)
      width=(.15 if bud else .34-.047*layer)*((sin(pi*t)**.68)*(.8+.41*t)+.018)
     v.append(p+size*h*(d*length+n*rise+s*width*u))
     if k and i:
      l=len(v)-1;f.append((l-N-2,l-1,l,l-N-1))
   add(v,f,r.choice(mats[layer:layer+2]))
def lotus():
 global group
 group='Teich'
 water=palette('78c6da 8ed6e7 a6e3ec')
 tube([Z*z for z in [0,.03,.05,.058]],[1.94,1.99,1.86,1.57],water[0],64)
 for j in range(8):
  a=j*.8
  tube([Z*.06+D(a+.04*i)*1.75 for i in range(6)],[.002,.01,.012,.012,.01,.002],water[2],5)
 stone=palette('919490 a7aba9 bbc1c1')
 for x,y,s in [(-1.45,-1.15,.26),(-1.68,-1,.18),(.55,-1.79,.16),(.32,-1.82,.095)]:
  ball(V((x,y,s*.48)),(s,s*.81,s*.48),r.choice(stone))
 grass=palette('246e36 378d43 56af44 247e52 189354 32ad58')
 for i in range(6):petal(V((-1.58,-.94,.09)),D(i)*.19+Z*U(.22,.44),.046,grass[i%3],.05)
 colors=[palette(c,.3) for c in ['627bcc 7895e1 93affc b5cbff','db5861 ef7379 ff9790 ffb6ab','fab964 ffdc7c fff19b fffbd1','da555f ff8689 ffa8ac ffc0c6']]
 gold=palette('ffb631 ffd762 fff096')
 for i,(x,y,z,s) in enumerate([(-.42,.09,2.01,.67),(-.54,-.84,.85,.53),(1.11,-.91,1.13,.51),(.28,.65,2.5,.65),(-1.33,.24,1.36,.43),(-1.06,.53,2.36,.34),(1.01,1.04,2.12,.32),(-1.06,-.55,.97,.74),(.86,.06,1.49,.72),(.48,-.88,.58,.73),(0,.93,.48,.86)]):
  p=V((x,y,z));n=V((x*.36,-.38 if i!=3 else 0,1)).normalized()
  group='Stiele'
  tube([V((.81*x,.84*y,0)),p*.56+D(i)*.075,p],[.078,.064,.05],grass[i%3])
  if i<5:
   group='Lotusblüten'
   bloom(p,n,s,colors[1 if i==4 else i],bud=i==3)
   if i!=3:
    ball(p+n*s*.41,(s*.21,s*.21,s*.22),gold[0])
    for j in range(12):
     q=p+n*s*.57+Z.rotation_difference(n)@(D(j*tau/12)*s*.15)
     ball(q,(.032,.032,.047),gold[1+j%2])
  elif i<7:
   group='Samenstände'
   tube([p-n*.08,p+n*.08,p+n*.24,p+n*.26],[.07,s*.79,s,s*.93],grass[1],20)
   for j in range(8):
    q=p+n*.26+Z.rotation_difference(n)@(D(j*2.4)*s*.235*sqrt(j))
    ball(q,(.036,.036,.027),grass[0])
  else:
   group='Lotusblätter'
   v=[p];f=[]
   for k in range(1,6):
    for j in range(48):
     a=tau*j/48;t=k/5
     h=.28*t+.12*t*t*sin(5*a+i)+.29*t*sin(a)-.17*t*cos(a+i)
     v.append(p+s*(D(a)*t*(1+.07*sin(5*a+i))+Z*h))
     l=len(v)-1;m=l+1 if j<47 else l-47
     f.append((0,l,m) if k==1 else (l-48,l,m,m-48))
   add(v,f,[grass[3+i%2]]*5+[grass[4+i%2]])
def bouquet(carnation):
 global group
 greens=palette('327332 418a30 59a838 236b42 358c4a 51a845')
 colors=[palette(c,.31) for c in ['b91337 d92343 f03455 ff4e62 ff7183','ec5579 ff7596 ff98aa ffafbe ffc3ca','f99eb7 ffbdd0 ffd0d9 ffe4e9 fff1f4']]
 purples=palette('5547ad 7256bf 8d64d6 a77be1 b695ed 8585e5',.29)
 heads=[(-1.12,-.24,1.72,.44),(-.8,.33,2.31,.48),(-.39,-.42,1.94,.46),(0,.1,2.87,.59),(.34,-.53,2.12,.46),(.88,.4,2.34,.5),(1.24,-.15,1.67,.47)] if carnation else [(-1.07,-.15,1.26),(-.84,.32,2.22),(-.59,-.34,1.68),(-.14,.42,1.91),(-.26,-.59,.98),(.23,.04,2.82),(.45,-.49,1.39),(.83,.35,1.9),(.79,-.29,1.03)]
 for i,data in enumerate(heads):
  x,y,z=data[:3];p=V((x,y,z));base=V((x*.55,y*.65,0))
  group='Stiele'
  path=[base+(p-base)*t*t+Z*z*(t-t*t) for t in (0,.25,.5,.75,1)]
  green=greens[i%3+(0 if carnation else 3)]
  tube(path,[.066,.061,.05,.044,.036],green)
  group='Laub'
  for j in range(1,4):
   for k in range(2):
    d=D(i*.31+j*1.17+k*pi)
    petal(path[j],d*U(.31,.59)+Z*U(.21,.6),.065 if carnation else .119,green,U(.08,.2),U(-.3,.3))
  n=V((x*.36,y*.65-.56,1)).normalized()
  if carnation:
   tube([p-n*.13,p,p+n*.08],[.046,.137,.103],green)
   group='Nelken'
   bloom(p,n,data[3],colors[[1,2,0,0,2,1,0][i]],True)
  else:
   n=V((x*.28,y*.25,1)).normalized()
   tube([p,p+n*.42],[.041,.026],green)
   group='Lavendelähren'
   for j in range(3):
    q=p+n*j*.195
    for k in range(5):
     d=D(k*tau/5+j*2+i)
     crystal(q,n*U(.19,.254)+d*U(.107,.159),.079,r.choice(purples[j:j+4]),1.5)
 if not carnation:
  group='Blüten am Boden'
  for x,y in [(-1.28,-.38),(-.56,-.92),(.96,-.62),(1.23,.12)]:
   ball(V((x,y,.046)),(.108,.076,.046),r.choice(purples))
def build(idx):
 global groups
 b.ops.wm.read_factory_settings(use_empty=True)
 r.seed(813+idx);groups={}
 name=NAMES[idx]
 if idx==0:lotus()
 else:bouquet(idx==2)
 low=min(p.z for v,_,_ in groups.values() for p in v)
 high=max(p.z for v,_,_ in groups.values() for p in v)
 H=[.92,.59,.48][idx];scale=H/(high-low)
 print(name,H,scale)
 sc=b.context.scene
 for label,(v,f,ms) in groups.items():
  mesh=b.data.meshes.new(label);mesh.from_pydata([(p-Z*low)*scale for p in v],[],f);mesh.update()
  if mesh.validate():raise RuntimeError('Invalid mesh '+label)
  obj=b.data.objects.new(label,mesh);sc.collection.objects.link(obj)
  mats=list(dict.fromkeys(ms))
  for m in mats:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',[mats.index(m) for m in ms])
  if label not in ['Teich']:
   mesh.polygons.foreach_set('use_smooth',[True]*len(f))
 sc.world=b.data.worlds.new('Studio');sc.world.color=(.43,.44,.49)
 for pos,power in [((-4,-5,7),410),((3,1,6),310),((4,-4,3),145)]:
  b.ops.object.light_add(type='AREA',location=V(pos)*scale);o=b.context.object;o.data.energy=power*.53*scale**2;o.data.shape='DISK';o.data.size=5*scale;o.rotation_euler=(Z*H*.5-o.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.camera_add();cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.8*scale
 sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
 sc.render.resolution_x=sc.render.resolution_y=1440;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.region_3d.view_location=Z*H*.5;sp.region_3d.view_distance=6.6*scale;sp.region_3d.view_rotation=(V((0,1,-.18))).to_track_quat('-Z','Y')
 cam.location=V((0,-10,4.7))*scale;cam.rotation_euler=(Z*H*.5-cam.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.select_all(action='DESELECT');b.context.preferences.filepaths.save_version=0
 path=str(TEMP/name)
 b.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 b.ops.export_scene.gltf(filepath=path+'.glb',export_format='GLB',export_cameras=False,export_lights=False,export_normals=True,export_texcoords=False)
 sc.render.resolution_percentage=34;sc.cycles.samples=3
 for k in range(2):
  if k:
   cam.location=V((6,8,4.7))*scale;cam.rotation_euler=(Z*H*.5-cam.location).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=str(TEMP/f'{idx}_{k}.png');b.ops.render.render(write_still=True)
for idx in (map(int,sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else range(3)):build(idx)

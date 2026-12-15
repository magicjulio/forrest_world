"""Generate three reference-based Forest models. bash .baumwerk/run -t 2 -P baumwerk/busch.py -- 0 1 2"""
from pathlib import Path
import bpy as b, sys, random as r, os
from math import *
from mathutils import Vector as V
ROOT=Path.cwd()
NAMES=['Bush','Water Spirit','Narcissus']
TEMP=ROOT/'.baumwerk/busch'
TEMP.mkdir(parents=True,exist_ok=True)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
U=r.uniform
def D(a):return V((cos(a),sin(a),0))
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def palette(s,e=.2):
 out=[]
 for h in s.split():
  m=b.data.materials.new(h);m.diffuse_color=c=color(h)
  p=m.node_tree.nodes.get('Principled BSDF')
  for k,v in [('Base Color',c),('Roughness',.76),('Emission Color',c),('Emission Strength',e)]:p.inputs[k].default_value=v
  out.append(m)
 return out
def add(group,points,faces,m):
 v,f,ms=groups.setdefault(group,([],[],[]));n=len(v);v.extend(points)
 for i,t in enumerate(faces):
  f.append(tuple(j+n for j in t));ms.append(m[i%len(m)] if isinstance(m,list) else m)
def tube(group,path,rad,m,N=8):
 path=list(map(V,path));v=[];f=[];x=X.copy()
 for i,p in enumerate(path):
  z=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
  if path[0].z==0 and p.z<.24:z=Z.lerp(z,max(0,(p.z-.1)/.14)).normalized()
  if abs(x.dot(z))>.98:x=z.orthogonal()
  y=z.cross(x).normalized();x=y.cross(z)
  for j in range(N):
   a=tau*j/N;q=p+rad[i]*(x*cos(a)+y*sin(a));q.z=max(q.z,0);v.append(q)
   if i:
    k=(i-1)*N+j;l=(i-1)*N+(j+1)%N;f.append((k,l,l+N,k+N))
 f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 add(group,v,f,m)
def basis(n):
 n=n.normalized()
 u=(Z if abs(n.z)<.93 else X).cross(n).normalized()
 return u,n.cross(u),n
def oval(group,c,s,m,N=12,K=8,ax=(X,Y,Z),irreg=0):
 u,v,n=ax;x,y,z=s;pts=[c-n*z];faces=[]
 for k in range(1,K):
  angle=pi*k/K-pi/2
  for i in range(N):
   a=tau*i/N
   pts.append(c+((u*(x*cos(a))+v*(y*sin(a)))*cos(angle)+n*(z*sin(angle)))*(1+irreg*sin(a*3+angle)*cos(angle)**2))
   j=i+1+(k-1)*N;l=j+1 if i<N-1 else j+1-N
   if k==1:faces.append((0,l,j))
   else:faces.append((j-N,l-N,l,j))
   if k==K-1:faces.append((j,l,(K-1)*N+1))
 pts.append(c+n*z);add(group,pts,faces,m)
def curved(group,path,radii,m,N=10,steps=4):
 path=list(map(V,path));p=[];rr=[]
 for i in range(len(path)-1):
  a,c=path[i:i+2];t0=(c-path[max(0,i-1)])*.5;t1=(path[min(len(path)-1,i+2)]-a)*.5
  for j in range(steps):
   t=j/steps;p.append(a+(c-a)*(3-2*t)*t*t+t0*t*(1-t)**2-t1*t*t*(1-t));rr.append(radii[i]*(1-t)+radii[i+1]*t)
 tube(group,p+[path[-1]],rr+[radii[-1]],m,N)
import json
# Closed meridian profiles, optionally scalloped along each latitude.
def skin(group,rows,m):
 N=len(rows[0]);f=[];ms=[]
 for i in range(len(rows)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N
   f.append((a,b,b+N,a+N));ms.append(m[i])
 f.extend([tuple(reversed(range(N))),tuple(range((len(rows)-1)*N,len(rows)*N))])
 add(group,sum(rows,[]),f,ms+[m[0],m[-1]])
def petal(group,p,d,n,L,W,h,m):
 w=n.cross(d).normalized();rows=[]
 for i in range(10):
  t=i/9;R=.014+sin(pi*t)**.76*(.83+.35*t)
  row=[]
  for j in range(10):
   a=j*tau/10;x=R*cos(a)
   row.append(p+d*(L*t)+w*(W*x)+n*(h*t*t+W*(.26*x*x+.19*sin(a)*R)))
  rows.append(row)
 skin(group,rows,[m]*9)
def bush():
 leaf=palette('437609 578f07 69ab08 78bb05 84c006 507e04 639c08',.35)
 ivory=palette('ffffec fffac8 ffffe2',.46);gold=palette('ffcc25',.46)[0]
 def shrub(c,R,H,small):
  N=20
  for k,(z,radius,height) in enumerate([(0,.88,.52),(.29,1,.46),(.64,.99,.36)]):
   if small:
    if k==2:break
    z,radius,height=[(0,.91,.56),(.32,1,.68)][k]
   phase=U(0,.45)
   rows=[]
   for level,(rad,h) in enumerate([(.73,0),(.93,.22),(1,.26),(.71,.707),(.32,.917),(.058,1)]):
    row=[]
    for j in range(N):
     a=j*tau/N+phase
     zig=(j%2-.5)*.136+.04*sin(a*3)
     row.append(c+D(a)*R*radius*rad*(1+.055*sin(a*5)+.029*cos(a*3))+Z*H*(z+height*(h+(zig if level in (1,2,3) else 0))))
    rows.append(row)
   base=[1,2,3][k] if not small else [5,6][k]
   skin('Laub',rows,[leaf[0],leaf[base-1],leaf[base],leaf[base],leaf[min(4,base+1)]])
  for a,h,rr,size in ([( -1.26,.74,.875,.243),(1.2,.72,.86,.19)] if small else [(-2.28,.573,.876,.23),(-.78,.566,.89,.183),(-1.32,.875,.834,.315),(-2.44,.81,.901,.19),(.17,.821,.9,.242),(1.5,.87,.82,.29),(2.65,.537,.929,.242),(1,.55,.909,.204)]):
   p=c+D(a)*R*rr+Z*H*h;n=(D(a)+Z*.64).normalized();u,v,n=basis(n)
   tube('Kelche',[p-n*.28,p],[.055,.052],leaf[2])
   for j in range(6):
    t=j*tau/6+.41;petal('Sterne',p,u*cos(t)+v*sin(t),n,size,size*.294,size*.18,ivory[j%3])
   oval('Pollen',p+n*.032,(size*.309,size*.309,size*.208),gold,16,8,(u,v,n))
 shrub(-X*.22,1.395,2.61,False)
 shrub(X*.87-Y*1.04,.775,1.41,True)

def spirit():
 blue=palette('209bc5 38bcd8 5ed7e7 88e7ec aff7f8',.45)
 petals=palette('318fb3 2eb6bc 52d2c4 78e6dc 80e2eb b2f39d 97f9ee',.41)
 def splash(c,d,L,m):
  curved('Wassertropfen',[c,c+d*.59*L+Z*.13*L,c+d*.91*L,c+d*L-Z*.102*L],[L*.012,L*.174,L*.108,L*.012],m,12,5)
 # Rising column and crown of spray
 tube('Quelle',[Z*z for z in [0,.122,.27,.39,.57,.72,1.04,1.24,1.38,1.59]],[.311,.35,.32,.126,.055,.049,.079,.153,.342,.567],blue[2],28)
 for j in range(11):
  d=D(j*tau/11);L=U(.32,.79)
  curved('Spritzwasser',[d*.21+Z*.09,d*.304+Z*L*.413,d*L*.6+Z*L*.81,d*L*.82+Z*L],[.108,.088,.052,.082],blue[j%3],12)
  oval('Perlen',d*L*.82+Z*L,(.082,.082,.132),blue[j%3],12,8,basis(d*.69+Z))
 for k,(z,rad,h,num) in enumerate([(1.36,.785,.3,7),(1.54,1.335,.362,10),(1.72,1.49,.616,11),(1.91,1.31,.705,10)]):
  for j in range(num):
   d=D(tau*(j+.45*k)/num)
   n=(Z*rad-d*h).normalized();axis=(d*rad+Z*h).normalized()
   oval('Lotus',Z*z+axis*hypot(rad,h)*.476,(.348 if k else .237,.138,hypot(rad,h)*.55),petals[(j+k*2)%7],16,12,(n.cross(axis),n,axis))
 # Rounded heart with two lobes and a central cleft
 rows=[]
 for j in range(1,32):
  a=(j/32-.5)*pi
  row=[]
  for i in range(80):
   t=-tau*i/80;x=.82*sin(t)**3+.18*sin(t);y=(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2)/16
   row.append(V((x*1.113*cos(a),-.83*sin(a),2.72+1.11*y*cos(a))))
  rows.append(row)
 # front contour indexed from the cleft towards the left
 skin('Wasserherz',rows,[blue[2]]*30)
 splash(V((-1.21,0,3.22)),V((-.014,0,.98)),.364,blue[1])
 splash(V((1.28,0,3.48)),V((-.244,0,1)),.31,blue[2])
 for s in (-1,1):
  splash(V((s*1.32,0,2.02)),V((s*.89,0,.55)),.346,petals[1])
  splash(V((s*1.54,0,2.43)),V((s*.79,0,.76)),.223,petals[3])
def narcissus():
 green=palette('176641 277c47 329359 39975c 1a7341',.28)
 yellow=palette('ffdb55 ffe66b ffd047 ffe879 ffe15b',.42)
 orange=palette('f99427 ffac36 ffc84c ffd659 d97520',.4)
 for j,(x,y,z,dx,dy,dz,L) in enumerate([
  (-.98,-.19,1.58,-.54,-1,.29,.514),(-.86,.316,2.1,-1,.09,.43,.473),
  (-.66,.08,2.51,-.47,-.76,1,.53),(.34,.14,2.49,.28,-.48,.93,.533),
  (.91,.18,2.06,1,-.38,.55,.489),(.825,-.29,1.36,.1,-1,.3,.504),
  (-.34,.65,1.63,-.21,1,.43,.532),(.5,.71,1.94,.37,1,.32,.5),
  (0,-.669,1.844,0,-1,.45,.668)]):
  c=V((x,y,z));u,v,n=basis(V((dx,dy,dz)))
  foot=V((x*.55,y*.54,0))
  curved('Stiele',[foot,foot+Z*.38,c-n*.28-Z*.481,c-n*.196,c],[.063,.059,.046,.048,.077],green[j%4])
  oval('Fruchtknoten',c-n*.087,(.082,.082,.135),green[2],12,8,(u,v,n))
  for i in range(6):
   t=tau*i/6+pi*.166+U(-.065,.065)
   petal('Blütenblätter',c,u*cos(t)+v*sin(t),n,L,L*.297,L*(.167+.078*(i%2)),yellow[(i+j)%5])
  rows=[]
  for h,rad in [(.02,.14),(.166,.229),(.341,.31),(.409,.42),(.459,.417),(.43,.328),(.29,.249),(.11,.114)]:
   row=[]
   for i in range(36):
    a=tau*i/36
    row.append(c+L*((u*cos(a)+v*sin(a))*rad*(1+.068*cos(6*a))+n*h*(1+.086*sin(6*a))))
   rows.append(row)
  k=0 if j%2 else 1
  skin('Nebenkrone',rows,[orange[i] for i in [k,k+1,k+1,k+2,k+2,k,4]])
  for i in range(6):
   p=c+L*(n*.246+(u*cos(i*tau/6)+v*sin(i*tau/6))*.081)
   tube('Staubfäden',[c,p],[.009,.007],yellow[1],6)
   oval('Staubbeutel',p,(.017,.017,.031),yellow[2],8,5,(u,v,n))
 for i in range(21):
  d=D(i*2.39996);h=U(.79,1.46) if d.y<-.3 else U(1.38,2.83)
  foot=d*U(.22,.6);rows=[]
  side=Z.cross(d)
  lean=U(.28,.91)
  for j in range(13):
   t=j/12;R=.059*(1-t)+.099*sin(pi*t)**.66+.006;row=[]
   for l in range(10):
    a=tau*l/10
    row.append(foot+Z*h*(1.46*t-.46*t*t)+d*(lean*t**1.95+R*(.31*sin(a)-.32*cos(a)**2))-side*R*cos(a))
   rows.append(row)
  skin('Schwertlaub',rows,[green[i%5]]*12)

def build(idx):
 global groups
 b.ops.wm.read_factory_settings(use_empty=True)
 r.seed(813+idx);groups={}
 name=NAMES[idx]
 [bush,spirit,narcissus][idx]()
 coords=[p.z for v,_,_ in groups.values() for p in v]
 H=json.loads((ROOT/'tree_sizes.json').read_text())[name]
 factor=H/(max(coords)-min(coords));base=Z*min(coords)
 sc=b.context.scene
 for label,(v,f,ms) in groups.items():
  v=[(p-base)*factor for p in v]
  mesh=b.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
  if mesh.validate():raise RuntimeError('Invalid mesh '+label)
  obj=b.data.objects.new(label,mesh);sc.collection.objects.link(obj)
  mats=list(dict.fromkeys(ms))
  for m in mats:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',[mats.index(m) for m in ms])
  if label!='Laub':
   mesh.polygons.foreach_set('use_smooth',[True]*len(f))
 sc.world=b.data.worlds.new('Studio');sc.world.color=(.43,.44,.49)
 for pos,power in [((-4,-5,7),410),((3,1,6),310),((4,-4,3),145)]:
  b.ops.object.light_add(type='AREA',location=V(pos)*factor);o=b.context.object;o.data.energy=power*.55*factor**2;o.data.shape='DISK';o.data.size=5*factor;o.rotation_euler=(Z*H*.5-o.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.camera_add();cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.8*factor
 sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
 sc.render.resolution_x=sc.render.resolution_y=1440;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.region_3d.view_location=Z*H*.5;sp.region_3d.view_distance=6.6*factor;sp.region_3d.view_rotation=(V((0,1,-.18))).to_track_quat('-Z','Y')
 cam.location=V((0,-10,3.54))*factor;cam.rotation_euler=(Z*H*.5-cam.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.select_all(action='DESELECT');b.context.preferences.filepaths.save_version=0
 path=str(ROOT/'Modelle'/name)
 b.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 b.ops.export_scene.gltf(filepath=path+'.glb',export_format='GLB',export_cameras=False,export_lights=False,export_normals=True,export_texcoords=False)
 sc.render.resolution_percentage=34;sc.cycles.samples=3
 for k in range(2):
  if k:
   cam.location=V((6,8,4.7))*factor;cam.rotation_euler=(Z*H*.5-cam.location).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=str(TEMP/f'{idx}_{k}.png');b.ops.render.render(write_still=True)
for idx in (map(int,sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else range(3)):build(idx)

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
def maple(p,a,L,m):
 d=(D(a)+Z*U(-1.6,1.3)).normalized();x=Z.cross(d).normalized();n=d.cross(x);q=U(-1.5,1.5);x=x*cos(q)+n*sin(q);n=d.cross(x)
 v=[p+n*L*.15];f=[]
 for i in range(-2,3):
  for j,h in enumerate([.31,.61,.52,.79,.69,1,.69,.79,.52,.61]):
   t=(i+(j-5)/10)*.89;v.append(p+(d*cos(t)+x*sin(t))*L*h*(1-.14*abs(i))+n*L*.08*cos(t*4))
 v.append(p-d*L*.17)
 for i in range(1,len(v)):f.append((0,i,i%(len(v)-1)+1))
 add(v,f,m)
def make(idx):
 global groups,group
 r.seed(501+idx);groups={};group='Stamm und Wurzeln'
 b.ops.wm.read_factory_settings(use_empty=True)
 name=['Maple','Wishing Tree','Wisteria'][idx]
 bark=palette(['482413 572c13 3b1b10 67371a','817e75 989483 626c77 a6a390','593117 683a1e 452411 784524'][idx].replace('  ',' '))
 wood=[bark[i] for i in (0,0,1,1,0,2,2,0,1,3,1,0)]
 if idx==2:
  tube([(0,0,0),(-.09,0,.19),(-.07,0,.39),(.25,0,.77),(.35,0,1.1),(.26,0,1.42),(-.27,0,1.93),(-.34,0,2.4),(.05,0,2.98),(-.1,0,3.55)],[.39,.31,.29,.21,.17,.15,.13,.09,.067,.02],wood,12)
 else:
  W=idx
  tube([(0,0,0),(-.025,0,.21),(0,0,.5),(.04*W,0,.72),(-.03*W,0,1.05),(0,0,1.36),(.06,0,1.93),(-.07,0,2.53),(.09,0,3.26)],[.295+W*.15,.202+W*.1,.17+W*.085,.15+W*.09,.15+W*.12,.143+W*.03,.119,.084,.025],wood,12)
  for j in range(9):
   d=D(j*tau/9);l=U(.42,.64)+.22*W
   tube([d*.08+Z*.48,d*.21+Z*.155,d*l*.72+Z*.07,d*l+Z*.015],[.09+.06*W,.117+.05*W,.056,.009],wood)
 if idx==0:
  leaves=palette('e34c10 ef6510 f97c0c ff9e12 db4812 ffb11a ce390e',.39)
  for i in range(56):
   a=i*2.4;d=D(a);t=i/56;h=1.55+2.10*t;R=(1.03+.23*sin(pi*t)-.87*t**2)*U(.78,1.03)
   p=Z*h+d*R;group='Äste'
   tube([Z*(h-.27),d*R*.46+Z*(h-.04),p-Z*.09,p],[.078,.047,.025,.01],wood)
   for j in range(12):
    q=p+D(j*2.4)*U(.07,.31)+Z*U(-.24,.25)
    tube([p-Z*.14,q],[.016,.005],bark[1],5)
    group='Ahornlaub';base=r.choice([0,1,2,3,4,5,6])
    for k in range(9):maple(q+D(k*2.4)*.045,k*2.4,U(.10,.169),leaves[r.choice([base,base,r.randrange(7)])])
    group='Äste'
  for i in range(12):
   d=D(i*tau/12);p=d*.69+Z*U(1.34,1.52)
   tube([Z*1.35,d*.52+Z*1.56,p],[.049,.026,.008],wood)
   group='Ahornlaub'
   for j in range(15):
    q=p+D(j*2.4)*U(.05,.23)+Z*U(-.1,.15)
    for k in range(6):maple(q,k*2.4,U(.11,.166),r.choice(leaves))
   group='Äste'
 elif idx==1:
  ice=palette('69a5d5 89c1e3 9ad3e6 a6e1ea bfdeef d9e9f6 98d9fa',.35)
  gold=palette('ffe080 fffbdc fffeff d5faff',1.25)
  for i in range(7):
   d=D(i*tau/7)
   tube([D(i*tau/7-1)*.34+Z*.06,D(i*tau/7-.68)*.22+Z*.36,d*.22+Z*.7,d*.22+Z*1.04,d*.6+Z*1.57,d*1.27+Z*1.77],[.105,.094,.069,.083,.086,.03],wood)
  for i in range(24):
   a=i*2.4;d=D(a);t=i/23;R=1.31*(1-t**2.65)**.65
   p=d*R+Z*(1.54+1.53*t+U(-.07,.07))
   if p.y<-.8 and abs(p.x)<.72:p.z+=.24
   group='Äste';tube([Z*1.07,d*R*.53+Z*(p.z-.35),p],[.087,.058,.027],wood)
   group='Eiskristalle'
   for j in range(15):
    l=U(.43,.69);v=D(j*2.4+a)*l+Z*(U(-.52,-.23) if j<8 else U(-.15,.17))
    c=min(5,max(0,int(t*3)+r.choice([-1,0,1,2])+(j>=8)))
    crystal(p,v,l*.35,ice[c],U(-.43,.43))
  for j in range(10):
   d=D(j*tau/10)
   if d.y<-.65:continue
   p=d*1.29+Z*1.59
   group='Äste';tube([Z*1.13,p],[.055,.025],wood)
   group='Eiskristalle'
   for k in range(12):
    crystal(p,D(k*2.4)*U(.26,.55)-Z*U(.33,.65),.19,r.choice(ice[:3]))
  for x,y,z,L in [(0,-.96,2.88,.62),(-.91,-1.34,2.3,.51),(.96,-1.25,2.29,.49),(0,1.08,2.75,.58)]:
   p=V((x,y,z))
   for j in range(11):
    a=j*tau/11;v=V((cos(a),sin(a)*.66,sin(a)*.74-.19))*L
    crystal(p,v,L*.239,ice[r.choice([3,4,5])])
   ball(p,(.105,.085,.1),ice[5])
  group='Wunschlichter' 
  for j,x in enumerate([-.79,-.56,-.42,0,.22,.46,.66,.85]):
   p=V((x,-.48-.12*cos(j),[.97,1.1,.91,1.25,.91,1.04,1.06,1.24][j]))
   tube([p,p+Z*.28,p+Z*1.04],[.012,.011,.009],gold[1])
   s=.143 if j==3 else U(.036,.068);ball(p,(s,s,s),gold[0 if j==3 else 3])
   ball(p+V((-.24,-.9,.28))*s,(s*.32,)*3,gold[2])
   if j==3:
    b.ops.object.light_add(type='POINT',location=p-V((0,.2,0)));o=b.context.object;o.data.energy=7;o.data.color=(1,.66,.2);o.data.shadow_soft_size=.26
 else:
  green=palette('709d19 8db52c 9dc83b 599016 88aa24',.28)
  lilac=palette('8461bc a481d8 b093e8 c2a6f2 9970cc',.39)
  for i in range(31):
   a=i*2.4;d=D(a);t=min(i,25)/25;R=1.46*(1-t**3)**.7*U(.76,1.04)
   p=d*R+Z*(1.53+2.05*t+U(-.12,.12))
   if i>=26:
    p=V([(-.07,-1.14,2.02),(.54,-1,1.71),(-.52,-1,1.58),(.38,.95,1.85),(-.34,.9,1.64)][i-26]);t=.27
   group='Äste';base=V((.3,0,1.2)) if t<.42 else V((-.3,0,2.05)) if t<.8 else V((0,0,2.94))
   tube([base,base.lerp(p,.47)+Z*.08,p-Z*.09,p],[.082,.054,.028,.012],wood)
   for j in range(5):
    q=p+D(j*2.4)*U(.12,.31)+Z*U(-.09,.11);group='Blütentrauben'
    L=U(.32,.65)
    tube([p,q,q-Z*L],[.016,.012,.003],green[0],5)
    for k in range(19):
     u=k/19;s=.078*(1-u*.68);v=D(k*2.4);c=q-Z*L*u+v*s*.72
     petal(c-v*s*.78,v*s*1.52-Z*s*1.76,s,lilac[r.randrange(5)],s*.35)
     if k%3==0:ball(c-Z*s*.55,(s*.65,s*.65,s*.88),lilac[2])
   group='Fiederblätter'
   for j in range(13):
    v=D(j*2.4+a);l=U(.3,.52);deflect=U(.1,.34)
    def stem(u):return p+v*l*u+Z*(.19*sin(u*pi)-deflect*u+.072)
    tube([p]+[stem(k/8) for k in range(9)],[.011]*9+[.003],green[0],5)
    for k in range(1,9):
     for side in (-1,1):
      u=k/9;petal(stem(u),Z.cross(v)*side*(.13-.068*u)+v*.077-Z*(.044+.069*u),.031, r.choice(green),.027,side*.44)
 sc=b.context.scene
 for label,(v,f,ms) in groups.items():
  mesh=b.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
  obj=b.data.objects.new(label,mesh);sc.collection.objects.link(obj)
  mats=list(dict.fromkeys(ms))
  for m in mats:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',[mats.index(m) for m in ms])
 sc.world=b.data.worlds.new('Studio');sc.world.color=(.43,.44,.49)
 for pos,power in [((-4,-5,7),410),((3,1,6),310),((4,-4,3),145)]:
  b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power*(.36 if idx==1 else .62);o.data.shape='DISK';o.data.size=5;o.rotation_euler=(Z*2-o.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.camera_add();cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.8
 sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
 sc.render.resolution_x=sc.render.resolution_y=1440;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.region_3d.view_location=Z*1.95;sp.region_3d.view_distance=6.6;sp.region_3d.view_rotation=(V((0,1,-.18))).to_track_quat('-Z','Y')
 cam.location=V((0,-10,3.54));cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.select_all(action='DESELECT');b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('baumwerk/entwurf/'+name+'.blend'),compress=True)
for idx in map(int,sys.argv[sys.argv.index('--')+1:]):make(idx)

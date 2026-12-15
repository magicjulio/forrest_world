"""Generate three reference-based Forest models. bash .baumwerk/run -t 2 -P baumwerk/blueten.py -- 0 1 2"""
from pathlib import Path
import bpy as b, sys, random as r, os
from math import *
from mathutils import Vector as V
ROOT=Path.cwd()
NAMES=['Lover Tree','Cherry Blossom','Ginkgo']
TEMP=ROOT/'.baumwerk/blueten'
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
def roots(group,base,size,spread,n,m):
 for j in range(n):
  d=D(j*tau/n+U(-.19,.19));l=spread*U(.76,1.08)
  curved(group,[base+d*size*.43+Z*size*1.52,base+d*size*.81+Z*size*.6,base+d*l*.75+Z*.092,base+d*l+Z*.022],[size*.33,size*.43,.082,.016],m,10)
def heart(c,n,R,m,tilt=0,depth=.32):
 u,v,n=basis(n);u=u*cos(tilt)+v*sin(tilt);v=n.cross(u)
 pts=[];f=[];N=40
 for k in range(1,8):
  a=(k/8-.5)*pi
  for i in range(N):
   t=-tau*i/N;x=sin(t)**3;y=(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2)/16
   pts.append(c+(u*x+v*y)*R*cos(a)+n*depth*R*sin(a))
   j=i+(k-1)*N;l=(i+1)%N+(k-1)*N
   if k>1:f.append((j-N,l-N,l,j))
   if k==1:f.append((7*N,l,j))
   if k==7:f.append((j,l,7*N+1))
 pts.extend([c-n*depth*R,c+n*depth*R]);add('Herzen',pts,f,m)
def lovers():
 dark=palette('735933 785f38 664c2c 866b43',.25)
 light=palette('cfa974 dcb682 b89366 e6be89',.26)
 teal=palette('217779 267f81 29908e 359b97 43a5a1 53ada7',.38)
 coral=palette('e17c70 e68a7a ee9688 f3a796 f6baa8 fbc9b7',.36)
 pink=palette('ffb5a2 ffd1c5 ffc2ce eab9c5 f8d9d3 e6aa95',.38)
 flecks=palette('b6aba1 cfaa98 d3b5a7 49a39a fbcbc0',.29)
 def bark(ms):return [ms[i] for i in (0,0,1,1,1,0,2,2,0,1,3,3,1,0,0,2)]
 A=V((-.36,.09,0));B=V((.86,-.22,0))
 wood=bark(dark)
 curved('Großer Stamm',[A,(-.34,.09,.19),(-.32,.08,.51),(-.35,.07,1.16),(-.42,.09,1.78),(-.3,.09,2.52)],[.616,.548,.515,.574,.547,.36],wood,16)
 roots('Wurzeln',A,.59,.9,6,wood)
 for j in range(7):
  d=D(j*tau/7)
  curved('Große Äste',[A+Z*.6,A+d*.69+Z*1.29,A+d*1.02+Z*1.58,A+d*1.12+Z*2.14],[.23,.169,.119,.047],wood)
 small=bark(light)
 curved('Kleiner Stamm',[B,(.92,-.22,.19),(.88,-.22,.34),(.71,-.25,.62),(.59,-.3,1.04),(.58,-.32,1.57)],[.468,.389,.39,.293,.154,.059],small,16)
 roots('Wurzeln',B,.4,.73,6,small)
 for j in range(6):
  d=D(j*tau/6)
  curved('Kleine Äste',[(.69,-.26,.62),V((.74,-.29,.94))+d*.32,V((.77,-.32,1.16))+d*.48,V((.85,-.35,1.54))+d*.65],[.11,.073,.054,.021],small)
 # fine growth bands across the little trunk
 for i in range(5):
  c=V((.9-.045*i,-.232,.38+.065*i));radius=.37-.021*i
  pp=[c+D(a)*radius+Z*(.026*sin(2*a)) for a in [tau*j/32 for j in range(33)]]
  tube('Jahresringe',pp,[.008]*len(pp),light[2],6)
 heart(V((.28,-.38,.373)),-Y,.392,pink[0],.06,.53)
 # central crown core and a ring of irregular, overlapping puffs for every tier
 for kind,levels,colors in [(0,[(2.03,1.12,.54,.42,0),(2.56,.98,.675,.65,1),(3.06,.62,.65,.59,2),(3.36,.18,.73,.548,4)],teal),(1,[(1.48,.65,.393,.26,0),(1.78,.53,.467,.36,1),(2.115,.35,.397,.355,3),(2.295,.13,.373,.28,4)],coral)]:
  label=['Türkiskrone','Korallenkrone'][kind]
  for k,(h,R,w,H,mi) in enumerate(levels):
   c=V(((-.46+k*.041) if not kind else (.83+k*.08),.02 if not kind else -.666,h))
   oval(label,c,(R+w*.66,R*.84+w*.67,H*1.05),colors[mi],28,16,irreg=.04)
   n=(10,8,6,3)[k]
   for j in range(n):
    a=j*tau/n+.54*k+U(-.14,.14);d=D(a);q=c+d*R*U(.86,1.06)+Z*H*U(-.24,.19)
    size=V((w*U(.87,1.13),w*U(.83,1.07),H*U(.93,1.16)))
    oval(label,q,size,colors[mi+r.choice([0,0,1])],24,14,irreg=.042)
    for count in range(r.randint(2,5)):
     normal=(d+D(a+pi/2)*U(-.58,.58)+Z*U(-.26,.68)).normalized()
     face=q+V((size.x*normal.x,size.y*normal.y,size.z*normal.z))*1.007
     s=U(.014,.046)*(1.4 if not kind else 1)
     oval('Tupfen',face,(s,s*U(.74,1.24),s*.46),r.choice(flecks[:3] if kind else pink[2:5]),9,5,basis(normal))
 # matching decorations face both viewing directions
 for sign in (-1,1):
  n=V((0,sign,0))
  ends=[(-1.73,1.81,-1.62,1.02),(-1.12,1.96,-1.3,.86),(-.37,1.96,-.24,1.21),(1.30,1.44,1.59,.879)]
  for i,(x,z,x2,z2) in enumerate(ends):
   y=sign*.51
   end=V((x2,y,z2));curved('Wunschbänder',[(x,y,z),(x*.55+x2*.45,y,.54*z+.46*z2),end],[.026,.028,.018],pink[5],8)
   heart(end,n,.091,pink[5],U(-.5,.5))
  for x1,z1,x2,z2,low in [(-1.72,1.91,-.98,1.98,.91),(-.41,1.93,.62,1.32,.83),(.97,1.42,1.64,1.59,.85)]:
   pts=[V((x1+(x2-x1)*t,sign*(.44+.14*sin(t*pi)),z1*(1-t)+z2*t-4*t*(1-t)*((z1+z2)*.5-low))) for t in (0,.18,.4,.6,.82,1)]
   curved('Girlanden',pts,[.024]*6,pink[5],8)
 # Distinct pink heart inlays conform to the surface by raycasting the crown.
 from mathutils.bvhtree import BVHTree
 pts,faces,_=groups['Türkiskrone'];bvh=BVHTree.FromPolygons(pts,faces)
 for sign in (-1,1):
  for x,z,S,tilt in [(-.6,2.82,.149,.27),(.02,3.66,.102,-.28),(-1.58,2.015,.091,.32),(.82,2.93,.085,.2)]:
   point,normal,_,_=bvh.ray_cast(V((x,sign*4,z)),V((0,-sign,0)))
   if point is not None:
    heart(point+normal*.01,normal,S,pink[2],tilt,.45)
    for dx,dz in [(.22,.03),(-.28,.071),(.17,-.12)]:
     pp,nn,_,_=bvh.ray_cast(V((x+dx,sign*4,z+dz)),V((0,-sign,0)))
     if pp is not None:oval('Tupfen',pp,(.042,.044,.026),pink[3],12,7,basis(nn))
 # Peach-coloured rising arc rising behind the crowns
 oval('Morgenrot',V((.499,.312,2.733)),(.734,.583,1.065),coral[5],30,18)
 oval('Morgenrot',V((1.263,.08,2.519)),(.4,.42,.424),coral[5],22,13)
def cherry():
 wood=palette("421216 511718 30090f 661b20",.24)
 bark=[wood[i] for i in [0,0,1,1,1,1,0,2,2,2,0,3,1,0]]
 petals=palette("fbc9d9 ffe1ec ffd8e9 fcedf3 ffeef3 f6c4df",.38)
 core=palette("d3426a 931342 9c1944 f1a4b9 fdd5db",.27)
 leaf=palette("a2a82a bdb827 8b9935 989139 d2c634",.32)
 curved('Stamm',[(-.123,0,0),(-.15,0,.19),(.03,.036,.52),(.18,.005,.85),(.127,0,1.204),(-.18,-.03,1.5),(-.27,-.015,1.78),(.025,0,2.1),(-.09,.017,2.405),(-.18,0,2.825),(-.14,.005,3.319)],[.38,.323,.235,.197,.167,.154,.128,.116,.084,.057,.024],bark,14,5)
 def flower(c,n,S):
  u,v,n=basis(n);a=U(0,tau)
  for j in range(5):
   t=a+tau*j/5;x=u*cos(t)+v*sin(t);y=n.cross(x);points=[c];faces=[]
   for h,k in enumerate([.33,.68,.89,1]):
    W=(.25,.504,.426,.29)[h]
    for b0 in range(5):
     side=b0*.5-1
     l=k+([-.08,.018,-.044,.018,-.08][b0] if h==3 else 0)
     points.append(c+S*(x*l+y*side*W+n*(.094*side*side+.33*l*l)))
     if b0==0:continue
     m=5*h+b0+1
     if h==0:faces.append((0,m-1,m))
     else:faces.append((m-6,m-1,m,m-5))
   add('Kirschblüten',points,faces,[core[3]]*4+[r.choice(petals)]*12)
  oval('Blütenmitte',c+n*S*.086,(S*.216,S*.216,S*.124),core[0],8,5,(u,v,n))
  for j in range(12):
   t=j*tau/12;d=cos(t)*u+sin(t)*v;end=c+S*(n*U(.25,.38)+d*U(.35,.598))
   tube('Staubfäden',[c+n*S*.133,end],[S*.023,S*.012],core[1],4)
   oval('Staubbeutel',end,(S*.044,)*3,core[2],5,3)
 def blade(c,d,s):
  u,v,w=basis(d);a=U(-1.22,1.22);x=u*cos(a)+v*sin(a);n=w.cross(x);pn=[];f=[]
  for j,width in enumerate([.03,.22,.262,.188,.008]):
   t=j/4;axis=c+w*(s*t)+n*(.07*s*sin(pi*t))
   pn.extend([axis-x*s*width,axis+n*width*s*.49,axis+x*s*width])
   if j:
    k=j*3;f.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
  add('Frühlingslaub',pn,f,r.choice(leaf))
 def bud(c,d,s):
  ax=basis(d);oval('Knospen',c+d*s*.42,(s*.33,s*.3,s*.54),core[3],8,5,ax)
  for i in range(3):
   v=ax[0]*cos(tau*i/3)+ax[1]*sin(tau*i/3)
   oval('Knospen',c+d*s*.59+v*s*.17,(s*.16,s*.154,s*.375),r.choice(petals),8,5,basis(d+v*.31))
   oval('Kelchblätter',c+d*s*.16+v*s*.14,(s*.1,s*.14,s*.226),leaf[2],6,4,basis(d+v*.43))
 # Hand-placed branch junctions follow the original drawing in the frontal plane
 branches=[
 ([(.086,.02,.69),(.4,-.01,.935),(.732,-.05,.867),(1.128,-.081,1.013),(1.485,-.095,.944),(1.832,-.124,.935)],.119,1),
 ([(.622,-.05,.88),(.723,.015,1.17),(.872,.11,1.449),(1.114,.12,1.552)],.082,0),
 ([(.685,.02,1.115),(.537,-.06,1.335),(.51,-.08,1.484)],.036,0),
 ([(-.155,-.03,1.45),(-.585,-.05,1.411),(-.893,-.076,1.495),(-1.165,-.1,1.508),(-1.536,-.14,1.69)],.109,1),
 ([(-.642,-.056,1.437),(-.911,-.051,1.278),(-.865,-.045,1.021),(-1.094,-.046,.739)],.07,0),
 ([(-.87,-.06,1.016),(-.677,-.16,.889)],.028,0),
 ([(-1.166,-.089,1.5),(-1.227,-.02,1.878),(-1.592,.04,1.984)],.043,0),
 ([(-1.165,-.09,1.51),(-1.267,-.19,1.317),(-1.391,-.218,1.223)],.042,0),
 ([(-.569,-.059,1.407),(-.731,-.115,1.696),(-.722,-.16,2.139)],.059,1),
 ([(.018,0,2.075),(.375,.02,2.031),(.785,.07,2.105),(1.036,.1,2.025),(1.337,.103,2.081),(1.51,.115,2.316)],.083,1),
 ([(.418,.03,2.042),(.734,-.105,2.274),(.795,-.1,2.485)],.06,1),
 ([(.649,.055,2.099),(.825,-.014,1.878),(1.139,-.04,1.753)],.048,0),
 ([(1.136,.1,2.055),(1.251,.051,2.29),(1.118,.014,2.353)],.028,0),
 ([(-.13,0,2.565),(-.455,-.048,2.504),(-.627,-.067,2.681),(-.801,-.084,2.671)],.064,0),
 ([(-.169,0,2.686),(.205,-.084,2.839),(.398,-.115,3.057),(.685,-.079,3.156)],.061,0),
 ([(-.159,0,2.804),(-.114,-.013,3.073),(-.15,.016,3.344)],.052,0)]
 for i,(path,R,open_bloom) in enumerate(branches):
  pp=list(map(V,path));d=(pp[-1]-pp[-2]).normalized();end=pp[-1]
  curved('Zweige',pp,[R*(1-k/(len(pp)-1))+.011 for k in range(len(pp))],bark,9,3)
  for j in range(3):
   blade(end-d*U(.04,.18),d*.69+D(j*2.4+i)*.76+Z*U(-.96,.79),U(.122,.196))
  if open_bloom:flower(end,V((U(-.55,.55),-1,U(-.34,.73))),U(.128,.173))
  else:bud(end,d,.133)
 # Multiple depth planes keep the same intricate lattice when viewed from the side
 for i in range(11):
  side=(-1)**i
  start=V([(.14,0,.855),(-.16,0,1.494),(-.208,0,1.84),(.005,0,2.104),(-.163,0,2.734)][i%5])
  d=V((U(-.58,.58),side,.265)).normalized();end=start+d*U(.59,1.32)
  middle=start.lerp(end,.48)-Z*.134
  curved('Tiefenäste',[start,middle,end-d*.17+Z*.046,end],[.078,.048,.03,.01],bark,8)
  for j in range(3):
   vec=D(U(0,tau))+Z*U(-.27,.85);q=end+vec*U(.136,.281)
   tube('Zweige',[end,q],[.022,.008],wood[0],7)
   blade(end,vec-Z*.782,.2)
   if j==1:bud(q,vec.normalized(),.121)
   elif side>0 or j!=0:flower(q,d+vec*.39,U(.116,.155))
 # Frontal flowers, each wired into the nearest branch
 for i,(x,z,size) in enumerate([(-1.178,1.69,.176),(-.464,1.477,.166),(.069,1.707,.178),(.572,1.797,.166),(1.348,1.015,.198),(.868,2.478,.194),(-.063,2.72,.196),(.395,2.999,.143),(-.169,3.136,.157),(-.675,2.088,.162)]):
  c=V((x,-.26,z));base=min([V(q) for path,_,_ in branches for q in path],key=lambda q:(q-c).length)
  tube('Blütenstiele',[base,c],[.023,.008],wood[0],6)
  flower(c,V((U(-.36,.42),-1,U(-.16,.61))),size)
  if i%2==0:blade(base,c-base+X*.209,.179)
def ginkgo():
 bark=palette('454344 505052 3c3b3e 616164',.25)
 mats=palette("ffd417 ffc400 f6a305 f4dc0b ffe434 e9be04 a7ab12 bec623 88a11b 759414 e89d04",.38)
 wood=[bark[i] for i in [0,0,1,1,1,1,0,2,2,2,0,3,1,0]]
 curved('Stamm',[(0,0,0),(0,0,.147),(-.012,0,.35),(.002,0,.735),(-.017,0,1.207),(-.002,0,1.892),(-.057,0,2.781),(.01,0,3.543),(-.063,0,3.986)],[.265,.221,.186,.166,.167,.147,.108,.053,.017],wood,14)
 roots('Wurzeln',V((0,0,0)),.252,.622,8,wood)
 def fan(c,d,L,m):
  u,v,w=basis(d);a=U(-1.26,1.26);x=u*cos(a)+v*sin(a);n=w.cross(x)
  p=[c,c+d*.034];f=[]
  # double-lobed pleated ginkgo blades with a pronounced median cleft
  for i in range(13):
   angle=(i-6)*.178;R=(.84,.92,.974,1,.97,.94,.61,.94,.97,1,.974,.92,.84)[i]
   axis=w*cos(angle)+x*sin(angle)
   p.append(c+d*.034+L*(axis*R+n*((i%2)*.072-.1*cos(angle*2.7))))
   if i:f.append((1,i+1,i+2))
  p[0]=p[1]-x*.006
  p.append(p[1]+x*.006);p.append(c)
  f.append((0,len(p)-1,len(p)-2));add('Fächerblätter',p,f,m)
 for i in range(63):
  t=i/62;a=i*2.39996;d=D(a);h=1.36+2.406*t
  R=(.85+.36*sin(pi*t**.68)-.81*t**3)*U(.77,1.04)
  c=Z*h+d*R
  mid=c-d*R*.46-Z*U(.08,.182)
  curved('Leitäste',[Z*(h-.209),mid,c-d*.126-Z*.072,c],[.052,.031,.016,.009],wood,7,2)
  for j in range(9):
   v=D(j*2.4+i);end=c+v*U(.082,.304)+Z*U(-.18,.214)
   tube('Zweige',[c,end],[.014,.005],bark[1],5)
   green=r.random()<(.12+.41*abs(end.x)**2+.33*(t>.91)+.255*(t<.12))
   base=r.choice([6,7,8,9] if green else [0,1,2,3,4,5,10])
   for k in range(8):
    axis=(D(k*2.39996+i+j)+Z*U(-1.28,1.82)).normalized()
    m=base if r.random()<.58 else r.choice([0,1,2,3,4,5,6,7,10])
    fan(end,axis,U(.092,.149),mats[m])

def build(idx):
 global groups
 b.ops.wm.read_factory_settings(use_empty=True)
 r.seed(813+idx);groups={}
 name=NAMES[idx]
 [lovers,cherry,ginkgo][idx]()
 sc=b.context.scene
 for label,(v,f,ms) in groups.items():
  mesh=b.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
  if mesh.validate():raise RuntimeError('Invalid mesh '+label)
  obj=b.data.objects.new(label,mesh);sc.collection.objects.link(obj)
  mats=list(dict.fromkeys(ms))
  for m in mats:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',[mats.index(m) for m in ms])
  if label in ['Türkiskrone','Korallenkrone','Tupfen','Herzen','Morgenrot','Wurzeln','Großer Stamm','Kleiner Stamm']:
   mesh.polygons.foreach_set('use_smooth',[True]*len(f))
 sc.world=b.data.worlds.new('Studio');sc.world.color=(.43,.44,.49)
 for pos,power in [((-4,-5,7),410),((3,1,6),310),((4,-4,3),145)]:
  b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power*.53;o.data.shape='DISK';o.data.size=5;o.rotation_euler=(Z*2-o.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.camera_add();cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.8
 sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
 sc.render.resolution_x=sc.render.resolution_y=1440;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.region_3d.view_location=Z*1.95;sp.region_3d.view_distance=6.6;sp.region_3d.view_rotation=(V((0,1,-.18))).to_track_quat('-Z','Y')
 cam.location=V((0,-10,3.54));cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
 b.ops.object.select_all(action='DESELECT');b.context.preferences.filepaths.save_version=0
 path=str(ROOT/'Modelle'/name)
 b.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
 b.ops.export_scene.gltf(filepath=path+'.glb',export_format='GLB',export_cameras=False,export_lights=False,export_normals=False,export_texcoords=False)
 sc.render.resolution_percentage=34;sc.cycles.samples=3
 for k in range(2):
  if k:
   cam.location=V((6,8,4.7));cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=str(TEMP/f'{idx}_{k}.png');b.ops.render.render(write_still=True)
for idx in (map(int,sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else range(3)):build(idx)

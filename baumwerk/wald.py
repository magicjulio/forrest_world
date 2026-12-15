"""bash .baumwerk/run -t 2 -P baumwerk/wald.py -- 0 1 2
Build Forest Spirit, Cuckoo Clock and Lemon Tree from the measured outlines of the Phase 4 artwork.
"""
from math import *
from pathlib import Path
import bpy
import sys
from mathutils import Vector as V

OUT = Path.cwd() / 'Modelle'
TEST = Path.cwd() / '.baumwerk/wald'
TEST.mkdir(parents=True,exist_ok=True)
OUT.mkdir(exist_ok=True)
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

def screen(x,y,depth):
    return V(((x-240)/100,depth,1.98+(2.4-y/100)*sqrt(1+.156**2)-depth*.156))

import random
def palette(name,colors,glow=.24):
    return [material(name+' '+str(i+1),c,glow) for i,c in enumerate(colors.split())]
def D(a):return X*cos(a)+Y*sin(a)
def rod(name,p,q,w,m): tube(name,[p,q],[w,w],m,12)
def disk(name,p,r,t,m,n=40):
    tube(name,[p+Y*t*.5,p-Y*t*.5],[r,r],m,n)
def hoop(name,p,r,w,m,n=48):
    pts=[p+r*(X*cos(tau*i/n)+Z*sin(tau*i/n)) for i in range(n+1)]
    tube(name,pts,[w]*len(pts),m,10)
def star(name,p,r,m,n=5,tilt=.2):
    vs=[p-Y*r*.4,p+Y*r*.22]
    faces=[]
    for i in range(n*2):
        a=tilt+pi*i/n
        vs.append(p+(X*cos(a)+Z*sin(a))*r*(.51 if i%2 else 1))
        k=2+(i+1)%(n*2)
        faces.extend([(0,i+2,k),(1,k,i+2)])
    add(name,vs,faces,m)
def lemon():
    bark=palette('Ocker','94640a 7a5309 966706 6f4f0a')
    tube('Stamm',[(0,0,0),(-.071,0,.37),(-.09,.02,.73),(-.073,.04,1.27),(.06,.03,2.1)],[.398,.368,.343,.337,.289],[bark[i] for i in [1,2,2,0,0,1,1,2]],8)
    lime=palette('Limette','427f00 498e00 579f00 65ad00 71b900 7dc000 396e00',.37)
    def canopy(name,outline,back,apex,base):
        rim=[screen(x,y,d) for x,y,d in outline+back]
        n=len(rim)
        apex=V(apex);base=V(base)
        upper=name=='Laubdach'
        skirts=[p.lerp(base,.18 if upper else .24) for p in rim]
        for j,q in enumerate(skirts):
            q.z= (rim[j].z-.245 if upper else .944+.108*cos(j*2.85))
        mantle=[p.lerp(apex,.39 if upper else .25) for p in rim]
        for j,q in enumerate(mantle):
            q.z=(3.40+.085*sin(j*1.41) if upper else rim[j].z+.818)
        v=[base]+skirts+rim+mantle+[apex]
        f=[];cs=[]
        for i in range(n):
            k=(i+1)%n
            col=int(max(2,min(5,3.8+(rim[i].x+rim[k].x)*.58)))
            f.append((0,1+k,1+i));cs.append(lime[0])
            f.append((1+i,1+k,1+n+k,1+n+i));cs.append(lime[1])
            f.append((1+n+i,1+n+k,1+2*n+k,1+2*n+i));cs.append(lime[col])
            f.append((1+2*n+i,1+2*n+k,len(v)-1));cs.append(lime[col])
        add(name,v,f,cs)
    canopy('Laubkranz',[(86,250,-.04),(113,254,-.51),(164,262,-1.02),(190,291,-1.24),(245,280,-1.38),(277,308,-1.37),(310,286,-1.19),(383,313,-.37),(393,270,-.03)],
           [(372,257,.52),(343,241,1),(268,259,1.33),(224,243,1.33),(181,262,1.2),(118,236,.74)],(.04,0,3.84),(-.01,0,.76))
    canopy('Laubdach',[(98,148,-.08),(159,157,-.91),(206,158,-1.16),(231,188,-1.34),(272,183,-1.41),(323,215,-1.23),(406,216,-.07)],
           [(376,191,.63),(330,164,1.06),(284,185,1.33),(226,165,1.38),(168,178,1.1),(111,150,.61)],(.19,.03,3.81),(.01,.01,1.62))

    # Fruit follows the actual low-poly surface rather than a bounding sphere.
    gold=palette('Zitronenschale','ffdc22 ffb819 ffe841',.35)
    stem=material('Fruchtstiele','58751c',.19)
    leaf=palette('Zitronenlaub','276913 4a8a10 94c730 358019',.3)
    skin=material('Nabel','d39117',.25)
    crown=bvh(['Laubkranz','Laubdach'])
    def citrus(angle,z,scale,tilt):
        d=D(angle); tangent=Z.cross(d)
        p,_,_,_=crown.ray_cast(d*3+Z*z,-d)
        if p is None:raise ValueError((angle,z))
        up=(Z+tangent*tilt+d*.14).normalized()
        hit=crown.ray_cast(d*3+Z*(z-.31),-d)[0]
        offset=max(0,(hit-p).dot(d)-.027) if hit else 0
        q=p+d*(.13+offset)-Z*.121
        c=q-up*.172*scale+d*.078
        tube('Fruchtstiele',[p-d*.135,p+d*.055+Z*.05,q+up*.062,q,c+up*.092*scale],[.024,.019,.016,.015,.025],stem,9,3)
        a=up.cross(d).normalized();b=up.cross(a)
        v=[];f=[];m=[];n=16
        profile=[(-.234,.004),(-.222,.028),(-.187,.036),(-.152,.083),(-.112,.117),(-.063,.139),(-.008,.144),(.054,.137),(.11,.116),(.148,.08),(.175,.039),(.184,.009)]
        for j,(h,r) in enumerate(profile):
            for k in range(n):
                u=tau*k/n
                v.append(c+(up*h+(a*cos(u)+b*sin(u))*r*(1+.013*cos(6*u)))*scale)
            if j:
                bridge(f,n*(j-1),n)
                m.extend([gold[1 if j<3 else 2 if j>9 else 0]]*n)
        f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
        add('Reife Zitronen',v,f,m+[skin,stem])
        for side in (-1,1):
            if side==1 and scale<.89:continue
            u=q+up*.062
            vec=(tangent*side*.251+d*.15+up*(.039+side*.06))*scale
            blade('Zitronenblätter',u,vec,d,scale*.077,leaf[1 if side==1 else 0],leaf[3 if side==1 else 1],leaf[2])
    for angle,z,size,tilt in [
        (-2.67,2.1,1.08,-.28),(-2.01,2.7,.93,.35),(-1.41,2.07,1.07,-.12),(-.829,2.39,1.11,.25),(-.206,1.78,.91,-.33),
        (-2.2,1.59,.88,.17),(-1.008,1.43,.97,-.37),(-1.5,3.257,.9,.27),(-.44,2.98,.83,.4),
        (.19,2.65,.91,-.31),(.79,2,.92,.17),(1.425,2.61,1.07,-.33),(1.89,1.75,1.1,.08),
        (2.47,2.246,1,-.38),(2.93,2.869,.91,.26),(2.83,1.61,.91,.14),(.8,3.15,.84,.22)]:
        citrus(angle,z,size,tilt)

def bvh(labels):
    from mathutils.bvhtree import BVHTree
    v=[];f=[]
    for label in labels:
        a,b,_=groups[label];n=len(v)
        v.extend(a);f.extend(tuple(j+n for j in w) for w in b)
    return BVHTree.FromPolygons(v,f)

def blade(label,p,d,normal,w,mat1,mat2,vein=None):
    side=normal.cross(d).normalized()
    n=d.normalized().cross(side)
    if n.dot(normal)<0:n=-n
    v=[];f=[];ridge=[]
    for i,r in enumerate([.027,.61,.94,1,.862,.58,.278,.003]):
        t=i/7;a=p+d*t+n*w*(.49*sin(t*pi)-.19*t)
        b=a+n*w*.29*r
        ridge.append(b)
        v.extend([a-side*r*w,b,a+side*r*w])
        if i:
            k=i*3;f.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
    add(label,v,f,[mat1,mat2]*7)
    if vein:tube(label,ridge[:6],[w*.057]*(len(ridge)-2),vein,6)

def spirit():
    rng=random.Random(606)
    bark=palette('Mandelholz','bb9c85 c9ac95 b19786 d0b099 a18477',.44)
    wood=[bark[i] for i in [3,0,1,1,0,2,2,0,1,1,2,2,2,0,1,1]]
    def bough(ps,rs,tag='Ranken'):
        tube(tag,ps,rs,wood,16,5)
    bough([(.25,0,.0),(.15,0,.21),(-.076,0,.49),(-.035,0,.71),(.40,.02,.83),(.78,.02,1.02),(.92,.03,1.43),(.91,0,1.87),(.765,0,2.32),(.38,.02,2.68),(.07,.1,3.09)],[.005,.091,.215,.245,.201,.166,.126,.112,.131,.148,.055])
    bough([(.25,.03,.13),(.23,.05,.391),(.25,.06,.64),(.58,.14,.8),(.824,.12,1),(.968,.06,1.31)],[.002,.063,.133,.125,.088,.012])
    bough([(-.058,-.068,.43),(-.211,-.076,.64),(-.19,-.1,.828),(-.02,-.123,.932),(.373,-.136,.953),(.66,-.16,1.142),(.74,-.144,1.35)],[.053,.128,.112,.092,.071,.061,.006])
    bough([(.934,-.066,1.58),(.777,-.41,1.37),(.608,-.61,1.29),(.357,-.711,1.265),(.112,-.743,1.274),(-.18,-.734,1.346)],[.108,.088,.068,.046,.039,.004])
    bough([(.933,-.007,1.535),(.733,-.48,1.416),(.472,-.746,1.413),(.234,-.787,1.487)],[.089,.059,.038,.002])
    bough([(.885,.116,1.408),(.64,.586,1.296),(.15,.769,1.186),(-.478,.605,1.403),(-.585,.507,1.704)],[.09,.092,.062,.025,.002])
    bough([(.79,.12,1.968),(.482,.159,2.058),(.012,.139,1.942),(-.58,.015,1.917),(-1.051,.023,2.173),(-1.264,.099,2.625)],[.129,.136,.112,.061,.047,.021])
    bough([(.924,.047,1.574),(.673,.399,1.96),(.442,.51,2.266),(.226,.678,2.74)],[.086,.143,.098,.053])
    bough([(.898,0,1.787),(.806,-.289,2.12),(.498,-.364,2.31),(-.1,-.324,2.46),(-.48,-.205,2.729)],[.123,.12,.08,.063,.031])
    bough([(.906,0,1.594),(.955,0,2.018),(1.256,-.086,2.333),(1.632,0,2.544)],[.108,.062,.043,.012])
    bough([(-.641,.006,1.946),(-.426,-.238,2.206),(-.391,-.369,2.716)],[.059,.045,.009])
    teal=palette('Geisterlaub','197589 197f90 228fa1 27a8ac 30b9b1 4dcab5 5ad5b7',.36)
    lights=palette('Feenlicht','2dd8bf 96f5db e3ffee c2ffed 6bead9',.88)
    mint=material('Glühender Kern','72f0e2',.59)
    crowns=[]
    def puff(label,center,radii,mat,n):
        crowns.append((center,radii))
        ball(label,center,radii,mat,n)
    def surface(x,y,front=True):
        # Intersect an orthographic viewing ray with the layered ellipsoids.
        origin=screen(x,y,0)
        ray=V((0,1,-.156))
        hit=[]
        for c,r in crowns:
            a=sum((ray[i]/r[i])**2 for i in range(3))
            b=sum(ray[i]*(origin[i]-c[i])/r[i]**2 for i in range(3))
            v=sum(((origin[i]-c[i])/r[i])**2 for i in range(3))-1
            if b*b>=a*v:
                h=sqrt(b*b-a*v)
                hit.extend([(-b-h)/a,(-b+h)/a])
        if not hit:return None
        return origin+ray*((min(hit)-.003) if front else (max(hit)+.003))
    for i in range(8):
        a=tau*i/8
        puff('Blättermeer',V((.28,.116,2.932))+D(a)*.958+Z*(.19*sin(a*2.4)),(.736,.723,.563),teal[1+i%4],28)
    for x,y,d,w,h,b,k in [
      (182,154,.06,1.10,1.11,.969,2),(264,109,-.15,.873,.957,.808,5),(335,141,-.14,.904,.912,.876,5),(360,204,.05,.724,.678,.894,1),
      (314,163,-.43,.898,.77,.911,4),(382,185,-.737,.621,.534,.752,5),(359,117,-.594,.519,.502,.624,5),
      (236,89,-.63,.744,.685,.664,4),(280,68,-.424,.629,.543,.615,5),(239,136,-.522,.826,.914,.726,3),
      (162,185,.13,.92,.758,.817,2),(114,185,-.67,.586,.594,.697,1),(137,181,-.938,.619,.572,.598,2),
      (167,154,-.97,.56,.594,.658,3),(117,134,-.972,.338,.288,.463,3)]:
        puff('Geisterkrone',screen(x,y,d),(w,b,h),teal[k],32)
    for x,y,d,dx,dz,k in [(206,47,-.6,-.168,.181,4),(208,45,-.58,.1,.2,4),(362,105,-.2,.192,.305,5),(420,167,-.59,.204,.028,5),(136,146,-.94,-.253,.269,3),(81,172,-.36,-.255,.032,2),(414,215,-.16,.114,.197,5)]:
        p=screen(x,y,d);tube('Blattspitzen',[p,p+V((dx*.63,0,dz*.65)),p+V((dx,0,dz))],[.106,.084,.013],teal[k],10,3)
    for x,y,z,r in [(270,49,-1.29,.109),(245,74,-1.34,.08),(153,135,-1.584,.096),(123,193,-1.56,.067),(375,124,-1.274,.077),(388,186,-1.493,.114)]:
        p=surface(x,y);star('Sternblüten',p,r,lights[1],5,.22)
        ball('Sternblüten',p,(r*.31,r*.29,r*.3),lights[3],12)
    for j in range(6):
        a=tau*j/6;p=surface(245+98*cos(a),140+51*sin(a),False)
        star('Sternblüten',p,.077,lights[1])
    for i,(x,y,d,sz) in enumerate([(120,307,-.415,.124),(150,335,-.202,.113),(177,297,-.603,.095),(342,286,-.54,.101),(365,332,-.286,.104),(304,317,.58,.087),(137,290,.646,.085)]):
        p=screen(x,y,d);q=p+Z*(1.304 if i!=1 else 1.377)
        tube('Lichtfäden',[p,p+Z*.419,q],[.009,.014,.028],teal[4],10)
        ball('Lichtperlen',p,(sz,sz,sz),lights[2],20)
        ball('Lichtperlen',p+Z*sz,(.034,.034,.045),lights[1],12)
    heart=screen(254,282,-.016)
    ball('Waldseele',heart,(.65,.525,.476),mint,40)
    ball('Waldseele',heart+V((-.265,0,-.165)),(.391,.43,.394),mint,28)
    for i in range(85):
        z=rng.uniform(-1,1);a=rng.random()*tau;v=D(a)*sqrt(1-z*z)+Z*z
        p=heart+V((v.x*.647,v.y*.523,v.z*.472));r=rng.uniform(.016,.052)
        if i%7==0:star('Seelenfunken',p,.085,lights[1],4)
        else:ball('Seelenfunken',p,(r,r,r*1.29),lights[rng.choice([1,1,2,3,4])],12)
    for loc in [heart-Y*.72,heart+Y*.72]:
        bpy.ops.object.light_add(type='POINT',location=loc)
        o=bpy.context.object;o.data.energy=17;o.data.color=(.09,1,.775);o.data.shadow_soft_size=.47

def cuckoo():
    bark=palette('Eichenholz','ab753e bc864a a66c33 b47f42 c28d52 9f652d',.29)
    shades=[bark[k] for k in (3,1,1,0,0,1,3,3,2,2,0,0,3,1,1,1)]
    tube('Stamm',[(0,0,0),(.01,0,.24),(.045,0,.63),(.048,.014,.99),(.03,.033,1.29),(.046,.05,1.74),(.019,.051,2.095),(-.084,.09,2.6),(-.09,.075,2.91)],[.483,.521,.501,.471,.482,.49,.517,.51,.363],shades,16,3)
    for k in range(8):
        d=D(k*tau/8-.16)
        l=[.96,1.01,1.12,.961,.96,1.09,1.108,1.093][k]
        tube('Wurzeln',[d*.252+Z*.84,d*.395+Z*.51,d*.615+Z*.231,d*l*.87+Z*.091,d*l+Z*.035],[.177,.183,.143,.081,.017],shades,16,4)
    for x,y,z in [(-1.28,-.04,1.839),(-1.16,.19,2.66),(1.225,-.12,2.154),(1.094,.268,2.673),(-.16,1.19,2.584),(.83,.979,2.037)]:
        q=V((x,y,z))
        tube('Äste',[V((.02,0,z-.804)),q*.592+Z*(z*.408-.384),q],[.27,.125,.061],shades,16,4)
    leaves=palette('Frühling','24983a 29a735 43af24 60b61a 7fc31a 97c91b',.36)
    def tuft(x,y,d,w,h,b,c):
        p=screen(x,y,d)
        radii=(w,b,h)
        ball('Blätterkissen',p,radii,leaves[c],32)
        for k in range(5):
            a=tau*k/5+.33
            q=p+X*(cos(a)*w*.633)+Z*(sin(a)*h*.446)-Y*(b*.317)
            ball('Laubwolken',q,(w*.538,b*.788,h*.667),leaves[max(0,min(5,c+(1 if cos(a-.7)>.3 else -1)))],24)
    tuft(216,136,.227,1.023,.759,.845,2)
    tuft(251,92,.074,.486,.417,.609,4)
    tuft(316,144,.36,.594,.649,.755,4)
    tuft(334,225,.452,.554,.611,.633,1)
    tuft(131,246,.214,.63,.602,.626,1)
    tuft(125,261,-.356,.64,.412,.362,2)
    tuft(264,149,-.312,.709,.46,.527,3)
    tuft(136,169,-.362,.61,.523,.546,3)
    tuft(359,212,-.247,.469,.32,.475,3)
    for i in range(8):
        a=tau*i/8
        ball('Rückwärtiges Laub',V((.095,.813,2.62))+X*.92*cos(a)+Z*.47*sin(a),(.489,.52,.467),leaves[round(2.6+1.6*sin(a))],24)
    dark=material('Dunkelnuss','6b3518')
    walnut=material('Zifferblatt','ad743e',.33)
    deep=material('Schatten im Gehäuse','784017',.14)
    gold=material('Messing','f8ca62',.62)
    cream=material('Schlaglicht','fff29f',.68)
    p=screen(245,304,-.489)
    disk('Zifferblatt',p,.398,.116,dark)
    disk('Zifferblatt',p-Y*.055,.369,.052,walnut)
    hoop('Zifferblatt',p-Y*.082,.379,.014,dark)
    center=p-Y*.098
    for i in range(12):
        a=tau*i/12;d=X*cos(a)+Z*sin(a)
        rod('Stundenmarken',center+d*.329,center+d*(.297 if i%3==0 else .312),.006, gold if i%3==0 else bark[5])
    for n,(direction,length) in enumerate([(Z,.302),(X,.235)]):
        h=center-Y*(.009+n*.027)
        rod('Zeiger',h,h+direction*length,.012,cream)
        q=h+direction*length*.657
        hoop('Zeiger',q,.039,.011,gold,20)
        star('Zeiger',q,.074,cream,4,0)
        ball('Zeiger',q-Y*.014,(.021,.014,.021),dark,12)
        tube('Zeiger',[h+direction*length*.83,h+direction*length*1.13],[.026,.002],cream,8)
    ball('Zeiger',center-Y*.059,(.032,.023,.032),gold,18)
    # Recessed pendulum housing with a rounded rectangular profile.
    q=screen(246,372,-.573)
    def housing(p,width,height,depth,m):
        v=[];f=[];n=32
        for offset in [depth*.5,-depth*.5]:
            for i in range(n):
                t=tau*i/n
                v.append(p+V((width*copysign(abs(cos(t))**.61,cos(t)),offset,height*copysign(abs(sin(t))**.66,sin(t)))))
        bridge(f,0,n);f.extend([tuple(reversed(range(n))),tuple(range(n,n*2))])
        add('Pendelgehäuse',v,f,m)
    housing(q,.285,.226,.194,deep)
    housing(q-Y*.095,.248,.199,.012,material('Seidenholz','935726'))
    q-=Y*.137
    rod('Pendel',q+Z*.204,q,.018,cream)
    ball('Pendel',q-Z*.018,(.092,.039,.092),gold,28)
    disk('Pendel',q-Z*.018-Y*.032,.067,.017,cream,28)
    # Tiny blue cuckoo with a flared tail and individual wing feathers.
    sky=palette('Federkleid','6688aa 86b3d5 a1ccdf 5984ab d0e4e6',.32)
    eye=material('Augen','314358')
    p=screen(246,231,-.708)
    disk('Kuckuckstür',p+Y*.223,.215,.146,deep,28)
    tube('Sitzstange',[p+Y*.351-Z*.142,p+Y*.028-Z*.159,p-Y*.092-Z*.157],[.042,.042,.034],deep,12)
    rod('Sitzstange',p-X*.236-Z*.144,p+X*.236-Z*.144,.026,gold)
    ball('Kuckuck',p-Z*.054,(.124,.13,.149),sky[0],26)
    ball('Kuckuck',p+Z*.079-Y*.023,(.108,.118,.116),sky[1],26)
    ball('Kuckuck',p-Y*.066-Z*.069,(.095,.077,.089),sky[1],22)
    tube('Schnabel',[p-Y*.122+Z*.06,p-Y*.223+Z*.038],[.043,.004],gold,8)
    for side in (-1,1):
        a=side*X
        for j in range(4):
            q=p+a*(.23+.082*sin(j*.95))+Z*(.146-j*.06)
            tip=q+a*.023+Z*.012
            tube('Schwingen',[p+a*.069-Z*.045,q.lerp(p,.24),q,tip],[.047,.063,.029,.003],sky[[2,1,0,3][j]],12,3)
        ball('Kuckuck',p+a*.051-Y*.126+Z*.094,(.013,.014,.017),eye,12)
        ball('Kuckuck',p+a*.051-Y*.14+Z*.099,(.004,.003,.004),cream,10)
        rod('Füße',p+a*.049-Z*.105,p+a*.049-Z*.152-Y*.036,.013,gold)
def finish(name,idx):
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
        if label not in ['Laubdach','Laubkranz','Stamm','Wurzeln','Rinde']:
            mesh.polygons.foreach_set('use_smooth',[True]*len(f))
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.42,.43,.5)
    for pos,power in [((-3,-5,7),180),((3,1,6),130),((4,-4,3),107)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object
        o.data.energy=power
        o.data.shape='DISK'
        o.data.size=5
        o.rotation_euler=(Z*2-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.8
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
            sp.region_3d.view_location=Z*1.98
            sp.region_3d.view_distance=6.6
            sp.region_3d.view_rotation=V((0,1,-.156)).to_track_quat('-Z','Y')
    cam.location=(0,-10,3.54)
    cam.rotation_euler=(Z*1.98-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(name+'.blend')))
    for m in bpy.data.materials:m.use_backface_culling=False
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',export_cameras=False,export_lights=False,export_normals=True,export_texcoords=False)
    sc=bpy.context.scene
    sc.cycles.samples=4
    sc.render.resolution_percentage=34
    for j,loc in enumerate([(0,-10,3.54),(7,7,4.5),(10,0,3.28)]):
        sc.camera.location=loc
        sc.camera.rotation_euler=(Z*1.98-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(TEST/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

for i in list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    (spirit,cuckoo,lemon)[i]()
    finish(['Forest Spirit','Cuckoo Clock','Lemon Tree'][i],i)

"""bash .baumwerk/run -t 3 -P baumwerk/frucht.py -- 0 1 2
Build Tangerine Tree, Rainbow Eucalyptus and Nest from the measured outlines of the Phase 4 artwork.
"""
from math import *
from pathlib import Path
import bpy
import sys
from mathutils import Vector as V

OUT = Path.cwd() / 'Modelle'
TEST = Path.cwd() / '.baumwerk/frucht'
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
def D(a):return X*cos(a)+Y*sin(a)
def palette(title,colors,glow=.22):
    return [material(title+str(i),c,glow) for i,c in enumerate(colors.split())]
def nest():
    # The personal Phase 4 reference shows a scalloped green dome.
    wood=palette('Haselnuss','ac7441 c58851 a16a3b b67b45')
    green=palette('Frühling','84bc2b 689c1e 537d19 71a923 628f20')
    tube('Stamm',[(.08,0,0),(.125,0,.24),(.15,0,.68),(.127,0,1.04),(.08,0,1.51)],[.42,.39,.348,.331,.31],[wood[i] for i in [3,0,0,2,2,2,2,0,0,0,1,1,1,1]],14)
    def dome(ox,oy,base,rx,ry,H,n,rot,tilt,lower):
        v=[];f=[];mats=[]
        for i in range(14):
            a=pi*.5*i/14
            for j in range(n):
                b=j*tau/n+rot
                x,y=rx*cos(b)*cos(a),ry*sin(b)*cos(a)
                z=base+H*sin(a)+(tilt*x+(.12 if j%2 else -.12))*(1-sin(a))**2
                v.append(V((ox+x,oy+y,z)))
            if i:bridge(f,(i-1)*n,n)
        apex=len(v);v.append(V((ox,oy,base+H)))
        for j in range(n):f.append((13*n+j,13*n+(j+1)%n,apex))
        add('Unterkrone' if lower else 'Kuppel',v,f,green[3 if lower else 0])
        v=v[:n];f=[]
        for j in range(n):
            q=v[j];v.append(V((ox+(q.x-ox)*.76,oy+(q.y-oy)*.76,q.z-.105)))
        for j in range(n):
            k=(j+1)%n;f.append((j,j+n,k+n,k))
        f.append(tuple(range(2*n-1,n-1,-1)))
        add('Sägekante',v,f,[green[2 if j%2 else 4] for j in range(n)]+[green[2]])
    dome(.04,.04,1.32,1.245,1.14,.91,18,-pi/2,.12,True)
    dome(-.04,0,1.966,1.64,1.48,1.98,20,-pi/2,.19,False)

    # Raised fork projecting out of the trunk to support the woven cup.
    willow=palette('Weide','683c22 85522d 986133 b8783f ce9251 e2ae69 ebc983',.18)
    feathers=palette('Blaumeise','285478 297da1 4ba8c7 75c8da ffcc58 fff5d4 23283b f29236 ffffff',.28)
    p=V((.78,-1.47,1.235))
    a=V((.15,0,.49));fork=V((.56,-.88,1.03))
    tube('Tragast',[a,(.36,-.38,.69),fork,p-Z*.042,p+X*.42+Z*.009,p+X*.63+Z*.17],[.17,.145,.116,.106,.064,.021],wood*3,12,4)
    for sign in (-1,1):
        tube('Astgabel',[fork,p+X*.19*sign+Y*.23-Z*.065,p+X*.305*sign-Y*.15+Z*.041,p+X*.385*sign-Y*.22+Z*.15],[.086,.072,.052,.025],wood*2,8,3)
    def blade(start,d,w,col):
        side=V((-d.z,0,d.x)).normalized()*w
        pts=[start,start+d*.41-side,start+d*.82-side*.54,start+d,start+d*.72+side*.66,start+d*.42+side,start+d*.52-Y*w*.48]
        add('Zweigblätter',pts,[(i,(i+1)%6,6) for i in range(6)],col)
    for branch,offset in [(p+X*.62+Z*.15,X),(p-X*.368-Y*.212+Z*.137,-X)]:
        for j,h in enumerate([.19,.01,-.16]):
            blade(branch,offset*(.23+.065*(j%2))+Z*h-Y*(j*.041),.073,green[[0,3,1][j]])
    def rim(t,h,dr=0):
        r=.225+.318*sqrt(h)+dr
        return p+V((r*cos(t),.783*r*sin(t),.375*h+.017*sin(3*t+.38)+.009*cos(7*t)))
    # Closed, concave bowl behind the crossing twigs.
    points=[];faces=[];n=42
    for i,(h,dr) in enumerate([(0,.0),(.07,-.008),(.24,-.006),(.5,-.009),(.75,-.008),(1,-.005),(1,-.08),(.76,-.105),(.4,-.115),(.25,-.144)]):
        points.extend(rim(j*tau/n,h,dr) for j in range(n))
        if i:bridge(faces,(i-1)*n,n)
    faces.append(tuple(reversed(range(n))));faces.append(tuple(range(len(points)-n,len(points))))
    add('Nestmulde',points,faces,willow[1])
    rng=random.Random(310)
    for i in range(7):
        path=[]
        for j in range(81):
            t=tau*j/80
            h=.05+i*.137+.031*cos(6*t+i*.72)+.014*sin(3*t+i)
            path.append(rim(t,h,.012+.014*sin(10*t+pi*i)))
        tube('Weidengeflecht',path,[.032]*len(path),willow[[2,3,2,4,3,2,4][i]],6)
    for i in range(20):
        path=[rim(i*pi/10+.13*(j/24-.5),.03+.94*j/24,.018-.018*cos(tau*j/7+pi*i)) for j in range(25)]
        tube('Flechtstreben',path,[.015]*len(path),willow[3+(i%3)],6)
    for i in range(3):
        path=[]
        for j in range(129):
            t=tau*j/128;twist=13*t+tau*i/3
            path.append(rim(t,1,.028*cos(twist))+Z*(.026*sin(twist)))
        tube('Geflochtener Rand',path,[.028]*len(path),willow[i+3],7)
    for i in range(22):
        t=rng.random()*tau;h=rng.uniform(.25,.79);s=rng.uniform(-.135,.19)
        path=[rim(t+.83*j/11,h+s*(j/11-.5),.037+.052*(j/11)**6) for j in range(12)]
        tube('Stroh',path,[.011*(1.12-.98*j/11) for j in range(12)],willow[rng.choice([1,4,5,6])],5)
    # A small blue tit with a cream mask, honey belly and two bright eyes.
    body=p+Z*.475+X*.051
    head=p-X*.036-Y*.066+Z*.738
    ball('Federkleid',body,(.303,.239,.307),feathers[1],26)
    ball('Federkleid',body-Y*.113-Z*.012,(.255,.158,.268),feathers[4],24)
    ball('Federkleid',head,(.27,.241,.243),feathers[2],28)
    for sign in (-1,1):
        c=head+X*(sign*.108)-Y*.14-Z*.046
        ball('Federkleid',c,(.143,.103,.139),feathers[5],20)
        eye=c+X*(sign*.006)-Y*.094+Z*.018
        ball('Knopfaugen',eye,(.039,.028,.046),feathers[6],16)
        ball('Augenlicht',eye-X*.009-Y*.025+Z*.016,(.012,)*3,feathers[8],10)
        wing=body+X*(sign*.233)-Y*.063
        ball('Flügel',wing,(.102,.157,.181),feathers[0],18)
        for i in range(3):
            c=wing+Y*(.033+i*.036)+X*sign*(.056-i*.008)-Z*(.014+i*.038)
            tube('Schwungfedern',[c-Y*.123,c,c+Y*.198-Z*.089],[.012,.051,.003],feathers[[3,2,1][i]],7,3)
    for i in range(3):
        b=body+X*.115+Y*.125
        tube('Schwanzfedern',[b,b+X*.208+Y*.095+Z*.038,b+X*(.365+.043*i)+Y*(.099+.052*i)+Z*(.103+.06*i)],[.045,.065,.016],feathers[[0,1,2][i]],8,3)
    for i in range(2):
        c=head+X*(.035*i-.015)+Z*.196
        tube('Schopf',[c,c+Z*.066+X*.021,c+Z*(.101-.027*i)+X*(.109+.055*i)+Y*.037],[.022,.036,.003],feathers[1+i],8,3)
    b=head-Y*.222-Z*.068
    tube('Schnabel',[b+Y*.019,b-Y*.028,b-Y*.125-Z*.027],[.052,.065,.006],feathers[7],8)

def rainbow():
    bark=palette('Bunte Schale','8c5a46 b47452 da9051 d77c71 e8b16b c17985 d4a0b7 9a5c60 a4ac30 a78338 f7cd3f a67443',.34)
    # Stripes follow the fluting of the trunk to its splayed roots.
    order=[3,4,0,2,8,1,7,5,4,2,8,0,2,4,5,7,9,10,1,7,4,1,4,5,1,0,8,9,0,3,7,1,8,0,1,9,7,5,0,10,2,4,8,1,10,4,6,5,4,1,3,1,5,2,4,6]
    n=len(order)
    def trunk(i,t):
        a=tau*i/n
        q=a+.045*sin(3*a+9*t)+.06*sin(4*t+2*a)+.038*sin(18*t+6*a)
        root=(.5+.5*cos(8*a+.5))**3
        r=.448+.143*t**4+.051*cos(4*a+5*t)+.041*sin(3*a+5*t)+(.1+.37*root)*(1-t)**10
        z=.011+2.145*t+(.085*(1-root)-.011)*(1-t)**11
        return D(q)*r+Z*z+X*(.039*sin(7*t)+.025)
    v=[];f=[];m=[]
    for level in range(31):
        t=level/30
        for j in range(n):v.append(trunk(j,t))
        if level:bridge(f,(level-1)*n,n);m.extend([bark[k] for k in order])
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]);m.extend([bark[0],bark[0]])
    add('Regenbogenrinde',v,f,m)
    for i,c in enumerate([8,2,4,5,8,3,5,6,9,2,10,8,4,6,10,3,6,4,8,3]):
        j=(i*17+2)%n;t0=.09+.03*(i%9);t1=min(1,t0+.32+.097*(i%6))
        path=[trunk(j,t0+(t1-t0)*k/11) for k in range(12)]
        tube('Abblätternde Borke',path,[.004+.028*sin(k*pi/11)**.77 for k in range(12)],bark[c],6)
    for j in range(9):
        d=D(j*tau/9)
        tube('Äste',[Z*1.17+d*.16,Z*1.64+d*.52,Z*1.91+d*.84,Z*2.15+d*1.07],[.181,.14,.093,.05],[bark[(3*j+k)%len(bark)] for k in (3,3,4,4,5,6,6,5,4,1,1,3)],12,3)
    green=palette('Laub','2c982b 39a52a 4eb828 62c12a 78c529 8cc82b 98d232 279530 4da931',.28)
    shine=palette('Licht','cee864 b5de57 c5e87a f9ffc0',.49)
    rng=random.Random(785)
    clusters=[(156,259,.35,.72,.68,0),(287,248,.5,.99,.7,1),(342,229,.06,.57,.53,3),(153,216,.22,.52,.62,2),(229,182,.31,.81,.54,5),(265,166,-.05,.51,.38,5),(200,214,-.4,.74,.57,3),(310,274,-.24,.58,.42,2),(163,195,-.61,.48,.41,4),(355,238,-.6,.38,.35,4),(275,208,-.68,.54,.42,4),(189,271,-.85,.56,.45,3),(226,265,-.74,.4,.36,4),(286,285,-.84,.39,.29,2)]
    for i,(x,y,depth,rx,rz,k) in enumerate(clusters):
        p=screen(x,y,depth);ry=rx*.875
        ball('Laubkuppeln',p,(rx,ry,rz),green[k],22)
        for j in range(9):
            a=j*tau/9;h=rng.uniform(-.45,.64)
            q=p+V((rx*.69*cos(a),ry*.68*sin(a),h*rz))
            b=rng.uniform(.25,.42)
            ball('Laubkuppeln',q,(b*rx,b*ry,b*rz),green[min(6,k+(1 if h>.24 else -1 if h<-.2 and k else 0))],14)
        q=p+V((.15*rx,-.21*ry,.46*rz))
        ball('Kronenlicht',q,(rx*.74,ry*.73,rz*.63),green[min(6,k+1)],18)
        for j in range(3):
            ax=-.48+.165*j;h=.49+.09*sin(i+j)
            spot=q+V((ax*.74*rx,-sqrt(max(.01,1-ax*ax-h*h))*.73*ry,h*.63*rz))
            ball('Glanzpunkte',spot,(.032,.017,.031),shine[(i+j)%3],10)
    for x,y in [(250,160),(207,208),(264,198),(271,213),(315,224),(190,246),(229,274),(296,229)]:
        # Project each small flower onto the visible side of the nearest lobe.
        def front(x,y):
            sy=screen(x,y,0);best=.5
            for cx,cy,dep,rx,rz,k in clusters:
                a=((x-cx)/100/rx)**2+((y-cy)/100/rz)**2
                if a<1:best=min(best,dep-rx*.875*sqrt(1-a))
            return best
        p=screen(x,y,front(x,y)-.036)
        for j in range(5):
            a=tau*j/5;ball('Sternblüten',p+(X*cos(a)+Z*sin(a))*.025,(.016,.016,.018),shine[3],8)
        ball('Sternblüten',p,(.022,.02,.022),shine[3],8)
def tangerine():
    rng=random.Random(741)
    U=rng.uniform
    wood=palette('Olivenholz','796539 907642 a5844b 826a3a 735f38')
    jade=palette('Jade','124934 13583e 166d46 168052 218961 279d68 37ac73 187a53 1c6244',.29)
    amber=palette('Fruchtschale','fbd241 f4b32a d4b530 a1ae2b eec035 fce672',.3)
    ivory=palette('Orangenblüten','fff9ce f8edaf fce4a0 ffc655 d5b653',.52)
    tube('Stamm',[(0,0,0),(.002,0,.24),(.01,0,.56),(.045,0,.83),(.07,0,1.14),(.01,0,1.62)],[.219,.205,.211,.207,.142,.093],wood[:4]*3,12)
    def twig(nodes,r=.097):
        path=[screen(*q) for q in nodes]
        tube('Fruchtäste',path,[r*(1-.79*i/(len(path)-1)) for i in range(len(path))],wood[:4]*2,8)
        return path[-1]
    limbs=[
        [(242,371,0),(207,318,-.04),(177,278,-.02),(151,249,.03),(153,169,.06)],
        [(243,374,.04),(219,319,.06),(201,244,.06),(188,174,.22),(147,146,.24)],
        [(248,363,.02),(272,309,-.09),(289,253,-.02),(292,163,.10),(304,132,.12)],
        [(244,346,0),(249,279,.21),(245,194,.13),(226,146,.08),(220,119,.08)],
        [(251,365,.03),(303,311,.09),(362,275,.2),(393,228,.22)],
        [(253,390,.02),(292,348,-.1),(350,311,-.05),(397,297,-.04)],
        [(247,320,0),(281,259,.12),(353,186,.14),(375,143,.18)],
        [(240,374,.17),(219,314,.67),(167,240,.79),(145,191,.93)],
        [(244,340,.04),(266,268,.76),(305,232,1.14),(304,178,1.0)],
        [(244,337,.02),(270,247,-.65),(303,179,-.74)],
        [(242,351,0),(184,320,-.63),(133,260,-.62)],
    ]
    for nodes in limbs:twig(nodes,.118)
    for nodes in [[(155,251,.04),(123,220,.02),(112,188,-.03)],[(179,280,-.02),(107,266,.07),(85,248,.07)],[(186,296,-.03),(117,307,.1),(85,308,.09)],[(246,230,.16),(202,205,-.05),(177,196,-.03)],[(285,268,0),(336,255,.02),(383,224,.08)],[(290,235,0),(244,211,.11),(225,170,.12)],[(291,311,.09),(331,283,.29),(389,302,.2)]]:
        twig(nodes,.064)
    def leaf(p,d,l,w,k):
        d=d.normalized()
        ax=d.cross(Y)
        if ax.length<.05:ax=d.cross(Z)
        ax.normalize()
        ax=(ax*cos(.42)+d.cross(ax)*U(-.84,.84)).normalized()
        normal=d.cross(ax).normalized()
        if normal.y>0:normal=-normal;ax=-ax
        v=[];f=[];m=[]
        for i,width in enumerate([.03,.57,.91,1,.86,.54,.028]):
            t=i/6;c=p+d*l*t+Z*(.077*sin(t*pi))+normal*(.038*sin(t*pi))
            v.extend([c-ax*w*width,c+normal*w*.26*width,c+ax*w*width])
            if i:
                j=3*i;f.extend([(j-3,j,j+1,j-2),(j-2,j+1,j+2,j-1)])
                m.extend([jade[k],jade[min(8,k+1)]])
        add('Lanzettblätter',v,f,m)
    def spray(p,count,L,shade):
        for j in range(count):
            angle=tau*j/count+U(-.22,.22)
            vec=V((cos(angle),U(-.9,.9),sin(angle)+.38))
            l=U(.79,1.18)*L
            k=rng.choice([0,1,1,2,2,3]) if shade else rng.choice([1,2,2,3,3,4,4,5])
            leaf(p,vec,l,U(.168,.278)*l,k)
    def connect(p):
        near=min([screen(*q) for a in limbs for q in a],key=lambda q:(q-p).length)
        if (p-near).length>.012:tube('Fruchtzweige',[near,p],[.032,.015],wood[0],6)
    for y in [.49,.88]:
        for x,z in [(117,208),(138,266),(190,173),(223,226),(248,172),(299,145),(344,196),(350,248),(311,290),(188,301),(252,290)]:
            p=screen(x,z,y);connect(p);spray(p,10,.5,True)
    leaves=[(103,264,-.06,.38),(91,314,-.1,.37),(113,189,-.02,.37),(146,164,-.2,.43),(170,151,-.11,.36),(220,132,-.13,.37),(254,134,-.15,.42),(298,139,-.04,.45),(351,180,-.18,.47),(373,151,-.09,.4),(383,228,-.18,.44),(370,275,-.21,.41),(401,301,-.14,.33),(329,316,-.24,.42),(271,316,-.54,.43),(214,315,-.27,.45),(160,333,-.12,.34),(148,293,-.29,.34),(203,248,-.48,.42),(239,210,-.32,.42),(285,182,-.45,.42),(279,242,-.51,.39),(114,268,-.29,.36)]
    for x,y,depth,l in leaves:
        p=screen(x,y,depth);connect(p);spray(p,rng.randint(6,9),l,y>281 or x<115)
    # Radial middle volume for both lateral views.
    for j in range(12):
        a=tau*j/12;p=V((1.13*cos(a),1.03*sin(a),2.13+.32*sin(3*a)))
        if p.y>-.6:connect(p);spray(p,9,.46,p.y>.2)
    fruits=[(151,173,-.68,.161,0),(308,146,-.56,.169,2),(360,233,-.26,.158,3),(271,263,-.73,.168,3),(200,326,-.59,.173,1),(107,285,-.39,.14,3),(176,199,.99,.168,0),(340,238,1.02,.175,1),(255,155,.97,.169,0)]
    for x,y,dep,r,k in fruits:
        q=screen(x,y,dep);connect(q+Z*r*.85)
        ball('Mandarinen',q,(r,r,r*.94),amber[k],20)
        tube('Fruchtstiele',[q+Z*r*.86,q+Z*r*1.25],[.018,.011],jade[0],6)
        for j in range(4):
            leaf(q+Z*r*.915,D(j*pi/2)+Z*.18,.063,.021,1)
        for j in range(5):
            n=(V((-.38,-1,.49))+V((U(-.24,.24),0,U(-.23,.23)))).normalized()
            ball('Poren',q+V((r*n.x,r*n.y,r*.94*n.z)),(.008,.006,.008),amber[5],6)
    def blossom(p,size):
        normal=V((U(-.48,.48),-1,U(.22,.68))).normalized()
        u=normal.cross(Z).normalized();v=normal.cross(u).normalized()
        for i in range(5):
            a=tau*i/5+size*5;d=u*cos(a)+v*sin(a)
            tube('Duftblüten',[p,p+d*size*.43,p+d*size*.81+normal*size*.11,p+d*size*.99+normal*size*.18],[.01,size*.24,size*.215,.006],rng.choice(ivory[:3]),7,2)
        ball('Staubgefäße',p+normal*.016,(size*.21,)*3,ivory[3],10)
    for x,y,depth,amount in [(118,219,-.72,1),(229,156,-.68,4),(160,276,-.72,4),(289,247,-.98,5),(308,324,-.84,3),(220,169,.95,4),(342,255,1.12,3)]:
        q=screen(x,y,depth);connect(q)
        for i in range(amount+3):
            a=2.4*i;vec=V((.165*cos(a),U(-.14,.05),.13*sin(a)+.082))
            p=q+vec*(.34 if i==0 else U(.72,1.29))
            tube('Blütenstiele',[q-Z*.038,p],[.013,.009],ivory[4],6)
            if i<amount:blossom(p,U(.075,.118))
            else:
                u=vec.normalized()
                tube('Knospen',[p-u*.05,p,p+u*.036,p+u*.061],[.01,.04,.031,.009],ivory[0],8,2)
def finish(name,idx):
    floor=min(p.z for v,f,c in groups.values() for p in v)
    for vs,_,_ in groups.values():
        for p in vs:
            p.z-=floor
            # Keep the root flare low, lengthen the stem, lift the canopy.
            if idx==1:
                h=p.z
                p.z=h+.673*min(1,max(0,(h-.15)/1.30))+.132*max(0,h-1.45)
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
        if label in ('Federkleid','Flügel','Knopfaugen','Augenlicht','Schopf','Laubkuppeln','Kronenlicht','Mandarinen','Knospen','Kuppel','Glanzpunkte'):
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
    for j,loc in enumerate([(0,-10,3.54),(7,7,4.5),(7,-7,4.1),(-6,-8,3.8)]):
        sc.camera.location=loc
        sc.camera.rotation_euler=(Z*1.98-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(TEST/f'{idx}{j}.png')
        bpy.ops.render.render(write_still=True)

for i in list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups={}
    (tangerine,rainbow,nest)[i]()
    finish(['Tangerine Tree','Rainbow Eucalyptus','Nest'][i],i)

import * as T from 'three'
import {SIZE,key,random,ground,forest,clamp,meadow,trail,northPath,eastPath} from './wachstum.js'
import {illuminate,loadModels,displays,release} from './pflanzen.js'

const {sin,cos,hypot,PI,max,min,exp,floor}=Math
const TAU=2*PI
const color=c=>new T.Color(c)

function night(scene,time){
  const rnd=random(0,0,98)
  scene.fog=new T.FogExp2(0x316082,.043)
  scene.background=color(0x316082)
  illuminate(scene)
  const sky=new T.Mesh(new T.SphereGeometry(160,48,32),new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,
    vertexShader:`varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    uniforms:{time,mist:{value:new T.Color()}},fragmentShader:`uniform float time;uniform vec3 mist;varying vec3 v;
    void main(){
      vec3 p=normalize(v);
      vec3 c=mix(mist,vec3(.078,.106,.29),smoothstep(.0,.48,p.y));
      c=mix(c,vec3(.021,.036,.13),smoothstep(.36,.85,p.y));
      c+=vec3(.03,.25,.19)*pow(max(0.,1.-abs(p.y-.52-.12*sin(p.x*6.+p.z*4.+time*.09))*4.),3.)*(.6+.4*sin(50.*p.x+sin(20.*p.z)));
      float horizon=.075+.034*sin(17.*p.x+5.*p.z)+.028*cos(p.z*36.+p.x*8.)+.009*cos(p.x*92.);
      c=mix(mist,c,smoothstep(horizon,horizon+.018,p.y));
      float moon=distance(p,normalize(vec3(.16,.52,-1.)));
      c+=vec3(1.,.92,.67)*(.26*exp(-moon*9.)+.8*exp(-moon*31.));
      vec3 disc=mix(vec3(1.,.98,.83),vec3(.99,.88,.66),moon*12.);
      c=mix(disc,c,smoothstep(.061,.063,moon));
      gl_FragColor=vec4(c,1.);
    }`
  }))
  scene.add(sky)
  const stars=[]
  for(let i=0;i<1050;i++){
    const a=TAU*rnd(),y=rnd(),b=Math.sqrt(1-y*y)
    stars.push(110*cos(a)*b,110*y,110*sin(a)*b)
  }
  const points=new T.BufferGeometry()
  points.setAttribute('position',new T.Float32BufferAttribute(stars,3))
  sky.add(new T.Points(points,new T.PointsMaterial({fog:false,color:0xfffadc,size:.4,transparent:true,opacity:.8})))

  return sky
}

function scenery(time){
  const vertices=[],rnd=random(0,0,25)
  for(let j=0;j<7;j++){
    const a=j*2.4,x=cos(a),z=sin(a)
    vertices.push(-z*.1,0,x*.1, z*.1,0,-x*.1, x*.59,.52+rnd()*.6,z*.59)
  }
  const tuft=new T.BufferGeometry()
  tuft.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
  tuft.computeVertexNormals()
  const lit=new T.MeshLambertMaterial({flatShading:true,side:T.DoubleSide})
  const plain=new T.MeshBasicMaterial()
  const soil=new T.MeshLambertMaterial({vertexColors:true})
  const stone=new T.DodecahedronGeometry(1),pole=new T.CylinderGeometry(1,1,1,6)
  const halo=new T.ShaderMaterial({
    uniforms:{time},transparent:true,blending:T.AdditiveBlending,depthWrite:false,
    vertexShader:`attribute vec3 center,tint,params;uniform float time;varying vec2 coord;varying vec3 shade;varying float fly;
    void main(){
      float t=time+params.z;fly=params.y;
      vec4 p=modelViewMatrix*vec4(center+fly*.23*vec3(sin(t),sin(t*1.3),cos(t)),1.);
      coord=uv-.5;shade=tint*(.85+.15*sin(t*3.)+fly*.23*sin(t*2.))*smoothstep(-36.,-4.,p.z);
      p.xy+=position.xy*params.x;gl_Position=projectionMatrix*p;
    }`,
    fragmentShader:`varying vec2 coord;varying vec3 shade;varying float fly;
    void main(){float r=length(coord)*2.;float a=max(0.,1.-r);
    gl_FragColor=vec4(shade*(.83*a*a*a+fly*1.6*exp(-r*r*200.)),1.);}`
  })
  return {tuft,lit,plain,soil,stone,pole,halo,dispose(){
    for(const obj of [tuft,lit,plain,soil,stone,pole,halo])obj.dispose()
  }}
}

function landscape(i,j,plants,kit,mobile){
  const x0=i*SIZE,z0=j*SIZE
  const rnd=random(i,j,202),group=new T.Group()
  const batches=[],glows=[],lamps=[]
  function batch(geometry,material=kit.lit){
    const matrices=[],colors=[]
    const obj=new T.Object3D()
    batches.push(()=>{
      if(!matrices.length)return
      const mesh=new T.InstancedMesh(geometry,material,matrices.length)
      matrices.forEach((m,k)=>{mesh.setMatrixAt(k,m);mesh.setColorAt(k,colors[k])})
      group.add(mesh)
      return mesh
    })
    return (x,y,z,w,h,d,c,ry=0,rx=0,rz=0)=>{
      obj.position.set(x,y,z);obj.scale.set(w,h,d);obj.rotation.set(rx,ry,rz)
      obj.updateMatrix();matrices.push(obj.matrix.clone());colors.push(color(c))
    }
  }
  const grass=batch(kit.tuft),rock=batch(kit.stone),post=batch(kit.pole),light=batch(kit.pole,kit.plain)
  function clear(x,z,r){
    return !plants.some(t=>(t.x-x)**2+(t.z-z)**2<r*r)
  }
  function lantern(x,z){
    if(x<x0||x>=x0+SIZE||z<z0||z>=z0+SIZE||!clear(x,z,.85))return
    const y=ground(x,z)
    post(x,y+.5,z,.055,1.08,.055,0x563443)
    for(const k of [1.01,1.41])rock(x,y+k,z,.23,.09,.23,0x512e36)
    light(x,y+1.21,z,.128,.38,.128,0xffdb77)
    lamps.push({x,z})
    glows.push({x,y:y+1.2,z,size:3.2,c:0xff9f28})
  }
  for(let k=0;k<2;k++){
    const z=z0+4+k*14,x=x0+6+k*13
    lantern(northPath(z)+72*Math.round((x0+12)/72)+(k?1.55:-1.55),z)
    lantern(x,eastPath(x)+96*Math.round((z0+30)/96)+(k?1.55:-1.55))
  }
  // Old stone gates mark occasional crossings along the northbound paths.
  if((i%3===0)&&((j+i)%4===2||(j+i)%4===-2)){
    const z=z0+10,x=northPath(z)+i*SIZE,y=ground(x,z)
    for(let k=0;k<=12;k++){
      const a=k*PI/12,X=x+3*cos(a),Y=y+1.5+3.4*sin(a)
      rock(X,Y,z,.66,.72,.74,0x365466,0,0,a)
      if(k===0||k===12)rock(X,y,z,.77,2.1,.83,0x26485a,0,0,.07)
      if(k%2===0)rock(X,Y+.43,z,.72,.42,.71,0x176051,0,0,a)
    }
  }
  for(let k=0;k<14;k++){
    const x=x0+rnd()*SIZE,z=z0+rnd()*SIZE,s=.14+rnd()**2*.99
    if(trail(x,z)<1.5+s||!clear(x,z,s+.64))continue
    const y=ground(x,z)
    rock(x,y-.07,z,s,s*.66,s*.83,0x264456,k,.12)
    rock(x,y+s*.29,z,s*.85,s*.39,s*.77,0x146356,k,.15)
  }
  const n=2*SIZE
  const land=new T.PlaneGeometry(SIZE,SIZE,n,n).rotateX(-PI/2)
  const pos=land.attributes.position,colors=new Float32Array(pos.count*3)
  const dark=color(0x0b303d),fern=color(0x145453),heath=color(0x343760)
  const path=color(0x59617a),gold=color(0xff9e4d),c=new T.Color()
  for(let k=0;k<pos.count;k++){
    const u=k%(n+1),v=floor(k/(n+1)),x=x0+u/2,z=z0+v/2
    pos.setXYZ(k,x,ground(x,z),z)
    const open=meadow(x,z),d=trail(x,z)
    c.copy(dark).lerp(fern,clamp(.46*sin(.67*x)*cos(z*.6)+.49))
    c.lerp(heath,clamp((open-.52)*1.6))
    c.lerp(path,clamp((1.52-d)/.85))
    // The same noise is used on both sides of any shared vertex.
    c.multiplyScalar(.85+.25*random(x*2,z*2,117)())
    const edge=clamp(min(u,v,n-u,n-v)/3)
    for(const t of plants){
      const size=min(1,t.h/6),r2=(x-t.x)**2+(z-t.z)**2
      if(r2<20*size)c.multiplyScalar(1-edge*(.32+.54*size)*exp(-r2/(5*size)))
    }
    for(const p of lamps){
      const r2=(x-p.x)**2+(z-p.z)**2
      if(r2<8)c.lerp(gold,.46*edge*exp(-r2/1.35))
    }
    c.toArray(colors,3*k)
  }
  land.setAttribute('color',new T.BufferAttribute(colors,3))
  land.computeVertexNormals()
  group.add(new T.Mesh(land,kit.soil))
  for(let k=0;k<(mobile?950:1950);k++){
    const x=x0+rnd()*SIZE,z=z0+rnd()*SIZE,d=trail(x,z)
    if(d<1.06){
      if(rnd()<.42){
        const s=.07+.2*rnd()
        rock(x,ground(x,z)-.024,z,s,.05,s*.78,0x647893,rnd()*PI)
      }
      continue
    }
    if(!clear(x,z,.45))continue
    const s=.085+rnd()**2*.21,a=TAU*rnd()
    grass(x,ground(x,z)-.025,z,s,s,s,meadow(x,z)>.71?
      (rnd()<.6?0x455282:0x347579):(rnd()<.4?0x127763:0x0e504b),a)
  }
  const [tufts]=batches.map(apply=>apply())

  for(let k=0;k<9;k++){
    const x=x0+rnd()*SIZE,z=z0+rnd()*SIZE
    glows.push({x,y:ground(x,z)+.45+rnd()**2*3.1,z,size:.14+rnd()*.23,c:k%4?0xffcd48:0x5dffff,move:1})
  }
  const geo=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1))
  geo.instanceCount=glows.length
  const attr=(name,fn)=>geo.setAttribute(name,new T.InstancedBufferAttribute(new Float32Array(glows.flatMap(fn)),3))
  attr('center',p=>[p.x,p.y,p.z]);attr('tint',p=>color(p.c).toArray());attr('params',p=>[p.size,p.move||0,rnd()*TAU])
  const lights=new T.Mesh(geo,kit.halo)
  lights.frustumCulled=false;group.add(lights)
  return {group,plants,update(d){
    tufts.visible=d<27
    lights.visible=d<36
  },dispose(){
    group.removeFromParent()
    land.dispose();geo.dispose()
    for(const mesh of group.children)if(mesh.isInstancedMesh)mesh.dispose()
  }}
}

export async function build(counts,versions,previous,{mobile=false,progress}={}){
  const assets=await loadModels(counts,versions,previous,{mobile,progress})
  const species=[...counts].map(([name,count])=>{
    const {h,width}=assets.get(name)
    return {name,count,h,width}
  })
  const {tile,homes}=forest(species)
  const scene=new T.Scene(),time={value:0}
  const sky=night(scene,time),kit=scenery(time),models=displays(scene,assets,mobile)
  const chunks=new Map(),trees=[]
  const blue=color(0x316082),dawn=color(0xb87591),pine=color(0x1e756e)
  function weather({x,z}){
    const tint=.64*sin(x*.023+z*.035)+.36*sin(.037*x-.024*z+.22)
    const mist=scene.fog.color
    mist.copy(blue).lerp(tint>0?dawn:pine,clamp((Math.abs(tint)-.26)*1.3))
    scene.background.copy(mist)
    sky.material.uniforms.mist.value.copyLinearToSRGB(mist)
  }
  let lastX=Infinity,lastZ=Infinity
  function stream(x,z){
    if(hypot(x-lastX,z-lastZ)<1.5)return
    lastX=x;lastZ=z
    const range=(i,j)=>hypot(max(0,Math.abs((i+.5)*SIZE-x)-SIZE/2),max(0,Math.abs((j+.5)*SIZE-z)-SIZE/2))
    // Load in the fog. A wider eviction radius avoids churn when turning back.
    for(let i=floor((x-60)/SIZE);i<=floor((x+60)/SIZE);i++){
      for(let j=floor((z-60)/SIZE);j<=floor((z+60)/SIZE);j++){
        const id=key(i,j)
        if(range(i,j)>60||chunks.has(id))continue
        const part=landscape(i,j,tile(i,j),kit,mobile)
        scene.add(part.group)
        chunks.set(id,{i,j,part})
      }
    }
    trees.length=0
    for(const [id,{i,j,part}] of chunks){
      const d=range(i,j)
      if(d>68){
        part.dispose();chunks.delete(id)
      }else{
        part.update(d)
        trees.push(...part.plants)
      }
    }
  }
  // A spiral of sparks rises through the crown on discovery.
  const sparkShape=new T.OctahedronGeometry(1)
  const sparks=new T.InstancedMesh(sparkShape,new T.MeshBasicMaterial({color:0xffe786}),34)
  const marker=new T.Object3D()
  let start=-10
  sparks.frustumCulled=false
  scene.add(sparks)
  return {scene,trees,ground,homes,assets,celebrate(tree,seconds){
    sparks.position.set(tree.x,tree.y,tree.z)
    sparks.scale.setScalar(min(1,max(.16,tree.h/8)))
    start=seconds
  },update(camera,seconds){
    weather(camera.position)
    stream(camera.position.x,camera.position.z)
    models.update(camera,trees)
    const age=seconds-start
    sparks.visible=age<2.6
    if(sparks.visible){
      for(let i=0;i<sparks.count;i++){
        const f=clamp((age-i*.018)/1.9),a=i*2.4+f*5,r=1.3+1.6*sin(f*PI+i*.026)
        marker.position.set(cos(a)*r,.3+6*f,sin(a)*r)
        const size=.07*sin(f*PI)
        marker.scale.set(size,size*2.6,size)
        marker.updateMatrix();sparks.setMatrixAt(i,marker.matrix)
      }
      sparks.instanceMatrix.needsUpdate=true
    }
    sky.position.copy(camera.position);time.value=seconds
  },dispose(keep){
    for(const {part} of chunks.values())part.dispose()
    sky.traverse(o=>{o.geometry.dispose();o.material.dispose()})
    sparks.dispose();sparks.geometry.dispose();sparks.material.dispose()
    models.dispose();kit.dispose();release(assets,keep)
  }}
}

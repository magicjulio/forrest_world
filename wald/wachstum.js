// Weltkoordinaten in Metern. Das Raster reserviert Baumplätze und feste Fundorte.
export const SIZE=24
const {floor,sin,cos,min,max,hypot,PI}=Math
export const key=(i,j)=>i+','+j
export const clamp=x=>max(0,min(1,x))
export function random(i,j,salt=0){
  let s=Math.imul(i,73856093)^Math.imul(j,19349663)^Math.imul(salt,83492791)
  return ()=>{
    s=s+0x6D2B79F5|0
    let t=Math.imul(s^s>>>15,1|s)
    t=t+Math.imul(t^t>>>7,61|t)^t
    return ((t^t>>>14)>>>0)/4294967296
  }
}

// Continuous functions in world space keep paths and hills aligned across edges.
export function meadow(x,z){
  return clamp(.45+.34*sin(x*.047+z*.023)+.32*cos(z*.062-x*.018))
}
function height(x,z){
  const slope=.31+.55*clamp((x*x+(z-12)**2)/1100)
  return 4.7+slope*(3.6*sin(.028*x+.018*z)+2.5*cos(z*.051-x*.022)
    +1.4*sin(.089*x+.073*z)+.61*cos(.14*z-.11*x)+.28*sin(.27*x+.17*z)-3.3)
}
// Interpolate on exactly the two triangles used by PlaneGeometry.
export function ground(x,z){
  const a=floor(2*x)/2,b=floor(2*z)/2,u=(x-a)*2,v=(z-b)*2
  const side=height(a+.5,b),back=height(a,b+.5)
  return u+v<=1?height(a,b)*(1-u-v)+side*u+back*v:
    height(a+.5,b+.5)*(u+v-1)+side*(1-v)+back*(1-u)
}
export const northPath=z=>6*sin(z*.069)-4.9*sin(z*.127)+2*sin(z*.029)-2.4*sin(z*.09)**2
export const eastPath=x=>-19+5*cos(x*.094)+5*sin(x*.052)
function repeat(d,span){return Math.abs(d-span*Math.round(d/span))}
export function trail(x,z){
  return min(repeat(x-northPath(z),72),repeat(z-eastPath(x),96))
}

const priority=['Wisteria','Cherry Blossom','Wishing Tree','Lavender','Carnation']
function sites(i,j,low){
  const out=[],n=low?4:3,step=SIZE/n
  for(let u=0;u<n;u++)for(let v=0;v<n;v++){
    const a=i*n+u,b=j*n+v,r=random(a,b,low?21:17)
    let x=(a+.5)*step+(r()-.5)*(low?1.5:3.3),z=(b+.5)*step+(r()-.5)*(low?1.5:3.3)
    if(low&&hypot(x,z-16.9)<4.8)continue
    if(!low){
      if(b===1&&(a===-1||a===0)){x=a===-1?-5.7:5.7;z=a===-1?10:9}
      if(a===-1&&b===0){x=-2.8;z=2.8}
      if(trail(x,z)<1.9||hypot(x,z-16.9)<5)continue
    }
    out.push({x,z,a,b,id:key(a,b),order:r(),angle:(r()-.5)*Math.PI*2})
  }
  return out
}

// Each species gets one guaranteed site. The rest of the world uses weighted
// sampling. A separate random number per species keeps unrelated choices stable
// when a new model arrives or a session count changes.
function pool(types,low){
  const local=new Map()
  const weight=types.reduce((sum,t)=>sum+t.weight,0)
  if(types.length){
    let ring=0,all=[]
    while(ring<4||all.length<types.length){
      for(let i=-ring;i<=ring;i++)for(let j=-ring;j<=ring;j++){
        if(max(Math.abs(i),Math.abs(j))!==ring)continue
        for(const s of sites(i,j,low))if(trail(s.x,s.z)>1.9)all.push(s)
      }
      ring++
    }
    const rank=s=>{
      if(!low&&s.b===1&&s.a===-1)return -3
      if(!low&&s.b===1&&s.a===0)return -2
      if(!low&&s.b===0&&s.a===-1)return -1
      return hypot(s.x,s.z-8)
    }
    all.sort((a,b)=>rank(a)-rank(b))
    // A few plants frame the entrance. Spread the other guaranteed finds along
    // different stretches of trail, avoiding a dense showcase at the spawn.
    types.forEach((type,index)=>{
      let best=0
      if(index>=(low?2:3)){
        const r=random(type.seed,0,57)
        const angle=r()*2*PI,radius=24+r()*42
        const x=radius*sin(angle),z=radius*cos(angle)
        let score=Infinity
        for(let k=0;k<all.length;k++){
          const s=all[k]
          const d=hypot(s.x-x,s.z-z)+.9*trail(s.x,s.z)
          if(d<score){score=d;best=k}
        }
      }
      local.set(all.splice(best,1)[0].id,type)
    })
  }
  function choose(s){
    let best=Infinity,choice
    for(const t of types){
      const score=-Math.log(1-random(s.a,s.b,t.seed)())/t.weight
      if(score<best){best=score;choice=t}
    }
    return choice
  }
  function populate(i,j,amount){
    if(!types.length)return []
    const slots=sites(i,j,low).sort((a,b)=>a.order-b.order)
    const n=floor(amount+random(i,j,low?51:52)())
    return slots.flatMap((s,k)=>{
      const home=local.get(s.id)
      if(!home&&k>=n)return []
      return [{...s,type:home||choose(s),home:!!home}]
    })
  }
  return {weight,populate,local,choose}
}

export function forest(species){
  const rank=t=>priority.includes(t.name)?priority.indexOf(t.name):priority.length
  const types=species.map(t=>{
    let seed=27
    for(const c of t.name)seed=(Math.imul(seed,31)+c.charCodeAt(0))|0
    return {...t,weight:t.count/t.h,seed}
  }).sort((a,b)=>rank(a)-rank(b)||a.name.localeCompare(b.name,'en'))
  const high=pool(types.filter(t=>t.h>=2),false)
  const low=pool(types.filter(t=>t.h<2),true)
  // One common density multiplier for both layers, counting individual plants.
  const scale=min(5.4/high.weight,52/low.weight)
  function tile(i,j){
    const plants=[]
    const open=meadow(i*SIZE+12,j*SIZE+12)
    const density=1.2-.4*open
    function add(s,x,z){
      const {name,h}=s.type
      const home=s.home
      const angle=home?Math.atan2(-x,16.9-z):s.angle
      plants.push({x,z,y:ground(x,z),angle,name,h,home})
    }
    for(const s of high.populate(i,j,scale*high.weight*density))add(s,s.x,s.z)
    if(!low.weight)return plants
    const homes=low.populate(i,j,0)
    const target=max(homes.length,floor(scale*low.weight*density+random(i,j,51)()))
    const x0=i*SIZE,z0=j*SIZE
    const trees=plants.slice(),planted=[]
    // Each new group starts anywhere in the tile. Some plants stay solitary,
    // others share a loose patch with their own species or a second species.
    let anchor,remaining=0,spread
    for(let k=0;k<target;k++){
      const home=homes[k],r=random(i,j,120+k)
      const first=!!home||!remaining
      const type=home?.type||(!first&&r()<.62?anchor.type:low.choose({a:i*128+k,b:j}))
      const angle=(r()-.5)*2*PI
      const radius=min(.95,max(.22,type.width*.46))
      let best=-Infinity,point
      for(let trial=0;trial<32;trial++){
        let x,z
        if(trial<18&&(home||!first)){
          const a=2*PI*r(),d=home?(trial?1.8*r():0):spread*Math.sqrt(r())
          x=(home||anchor).x+cos(a)*d
          z=(home||anchor).z+sin(a)*d
        }else{
          x=x0+r()*SIZE
          z=z0+r()*SIZE
        }
        const edge=min(x-x0,z-z0,x0+SIZE-x,z0+SIZE-z)
        if(edge<radius)continue
        let gap=min(trail(x,z)-1-radius,hypot(x,z-16.9)-4.5)
        for(const t of trees)gap=min(gap,hypot(x-t.x,z-t.z)-1.3-radius)
        for(const p of planted)gap=min(gap,hypot(x-p.x,z-p.z)-radius-p.radius-.14)
        if(gap>best){best=gap;point={x,z,type,radius}}
        if(gap>=0)break
      }
      if(!point||best<-.3&&!home){remaining=0;continue}
      planted.push(point)
      add({type,angle,home:!!home},point.x,point.z)
      if(first){
        anchor=point
        remaining=floor(6*r()**2.25)
        spread=1.1+1.9*r()
      }else remaining--
    }
    return plants
  }
  // Compute destinations even when their terrain is currently unloaded.
  const homes=new Map()
  const cells=new Set()
  for(const [p,n] of [[high,3],[low,4]])for(const id of p.local.keys()){
    const [a,b]=id.split(',').map(Number)
    cells.add(key(floor(a/n),floor(b/n)))
  }
  for(const id of cells)for(const t of tile(...id.split(',').map(Number)))if(t.home)homes.set(t.name,t)
  return {tile,homes}
}

import * as T from 'three'
import {distantModel} from './fernsicht.js'
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js'

const loader=new GLTFLoader()
export function illuminate(scene){
  scene.add(new T.HemisphereLight(0xc3deff,0x82789e,1.17))
  const sun=new T.DirectionalLight(0xffedc9,1.48)
  sun.position.set(-5,9,4)
  const rim=new T.DirectionalLight(0x66ccff,2.1)
  rim.position.set(1,4,-7)
  scene.add(sun,rim)
}

async function loadModel(name,height,version,mobile){
  const path='Modelle/'+encodeURIComponent(name)+'.glb'
  const {scene}=await loader.loadAsync(version?path+'?v='+encodeURIComponent(version):path)
  const bounds=new T.Box3().setFromObject(scene,true),size=bounds.getSize(new T.Vector3())
  if(!(size.y>0))throw Error('Das Modell hat keine messbare Höhe: '+name)
  const h=height??size.y,scale=h/size.y
  const width=Math.max(.01,size.x*scale),depth=size.z*scale
  const model=new T.Group()
  model.add(scene)
  scene.scale.multiplyScalar(scale)
  scene.position.multiplyScalar(scale)
  scene.position.x-=(bounds.min.x+bounds.max.x)*.5*scale
  scene.position.y-=bounds.min.y*scale
  scene.position.z-=(bounds.min.z+bounds.max.z)*.5*scale
  scene.traverse(o=>{
    if(!o.isMesh)return
    const old=o.material
    o.material=new T.MeshLambertMaterial({
      flatShading:!o.geometry.attributes.normal,color:old.color,side:old.side,
      map:old.map,vertexColors:old.vertexColors,alphaTest:old.alphaTest,
      emissive:old.color.clone().multiplyScalar(.105).add(old.emissive||new T.Color(0))
    })
    old.dispose()
  })
  const distant=distantModel(model,h,width,depth,mobile)
  return {name,height,version,h,width,depth,model,distant,dispose(){
    distant.dispose()
    model.traverse(o=>{
      if(!o.isMesh)return
      o.geometry.dispose();o.material.map?.dispose();o.material.dispose()
    })
  }}
}

export async function loadModels(counts,versions,previous,{mobile=false,progress}={}){
  const response=await fetch('tree_sizes.json',{cache:'no-store'})
  if(!response.ok)throw Error('tree_sizes.json konnte nicht geladen werden.')
  const heights=await response.json()
  for(const [name,height] of Object.entries(heights)){
    if(!Number.isFinite(height)||height<=0)throw Error('Ungültige Höhe in tree_sizes.json für '+name)
  }
  const assets=new Map()
  const loads=await Promise.allSettled([...counts.keys()].map(async name=>{
    const height=Object.hasOwn(heights,name)?heights[name]:undefined
    const version=versions?.[name],old=previous?.get(name)
    const reuse=old&&old.height===height&&old.version===version
    assets.set(name,reuse?old:await loadModel(name,height,version,mobile))
    progress?.(assets.size)
  }))
  const error=loads.find(r=>r.status==='rejected')
  if(error){
    release(assets,previous)
    throw error.reason
  }
  return assets
}
export function release(assets,keep){
  for(const [name,asset] of assets)if(asset!==keep?.get(name))asset.dispose()
}

export function displays(scene,assets,mobile=false){
  const nearLimit=mobile?16:21,farLimit=mobile?47:56
  const matrix=new T.Object3D(),sphere=new T.Sphere()
  const frustum=new T.Frustum(),projection=new T.Matrix4()
  const groups=new Map()
  for(const a of assets.values()){
    groups.set(a.name,{a,near:[],far:null,points:[]})
  }
  function update(camera,trees){
    camera.updateMatrixWorld()
    frustum.setFromProjectionMatrix(projection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
    const {x,z}=camera.position
    for(const g of groups.values()){g.used=0;g.points.length=0}
    for(const t of trees){
      const g=groups.get(t.name),{a}=g
      const d=Math.hypot(x-t.x,z-t.z)
      const reach=a.h<2?nearLimit+a.h*6:farLimit
      if(d>reach)continue
      sphere.center.set(t.x,t.y+a.h/2,t.z)
      sphere.radius=.51*Math.hypot(a.width,a.depth,a.h)
      if(!frustum.intersectsSphere(sphere))continue
      if(d<a.distant.band.y){
        let model=g.near[g.used]
        if(!model){
          model=a.model.clone()
          g.near.push(model);scene.add(model)
        }
        model.visible=true
        model.position.set(t.x,t.y,t.z)
        model.rotation.y=t.angle
        g.used++
      }
      if(d>a.distant.band.x)g.points.push(t)
    }
    for(const g of groups.values()){
      for(let k=g.used;k<g.near.length;k++)g.near[k].visible=false
      const n=g.points.length
      if(!n&&!g.far)continue
      if(!g.far||g.far.instanceMatrix.count<n){
        if(g.far){scene.remove(g.far);g.far.dispose()}
        g.far=new T.InstancedMesh(g.a.distant.geometry,g.a.distant.material,Math.max(16,2*n))
        g.far.frustumCulled=false
        scene.add(g.far)
      }
      g.far.visible=n>0;g.far.count=n
      const a=g.a
      for(let k=0;k<n;k++){
        const t=g.points[k]
        const d=Math.hypot(x-t.x,z-t.z)
        const scale=a.h<2?Math.min(1,(nearLimit+a.h*6-d)/6):1
        matrix.position.set(t.x,t.y,t.z)
        matrix.rotation.y=t.angle
        matrix.scale.setScalar(scale)
        matrix.updateMatrix()
        g.far.setMatrixAt(k,matrix.matrix)
      }
      if(n)g.far.instanceMatrix.needsUpdate=true
    }
  }
  return {update,dispose(){
    for(const g of groups.values())g.far?.dispose()
  }}
}

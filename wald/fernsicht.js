import * as T from 'three'

// Both meshes cover complementary pixels in the overlap, keeping opaque depth
// and avoiding a sudden switch. All parts use the same root, even for GLBs
// with transforms on individual branches.
function transition(material,band,root){
  const distant=!root
  material.customProgramCacheKey=()=>distant?'forest-far':'forest-near'
  material.onBeforeCompile=shader=>{
    shader.uniforms.band={value:band}
    if(root)shader.uniforms.root={value:root}
    shader.vertexShader=`
      uniform vec2 band;
      varying float lod;
      ${distant?'attribute vec3 glow; varying vec3 vGlow;':'uniform vec3 root;'}
    `+shader.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      ${distant?'vGlow=glow;':''}
      vec4 base=modelMatrix*${distant?'instanceMatrix[3]':'vec4(root,1.)'};
      lod=smoothstep(band.x,band.y,distance(base.xz,cameraPosition.xz));
    `)
    shader.fragmentShader='varying float lod;\n'+
      (distant?'varying vec3 vGlow;\n':'')+
      shader.fragmentShader.replace('#include <clipping_planes_fragment>',`
        #include <clipping_planes_fragment>
        float threshold=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
        if(threshold ${distant?'>=':'<'} lod)discard;
      `)
    if(distant)shader.fragmentShader=shader.fragmentShader.replace(
      '#include <emissivemap_fragment>','totalEmissiveRadiance=vGlow;')
  }
}

// Cluster nearby vertices within each material, then combine the simplified
// parts into one instanced 3D mesh per species. Coordinates stay in metres.
export function distantModel(model,h,width,depth,mobile=false){
  const end=(h<2?4.5+2*h:Math.min(18,9+h))*(mobile ? .78:1)
  const band=new T.Vector2(end-(h<2?2:4),end)
  const grid=(h<2?22:34)*(mobile ? .84:1)/Math.max(h,width,depth)
  const positions=[],colors=[],glow=[],indices=[]
  let flat=false
  model.updateMatrixWorld(true)
  model.traverse(o=>{
    if(!o.isMesh)return
    const geometry=o.geometry,mat=o.material
    const {position,color}=geometry.attributes
    transition(mat,band,new T.Vector3().applyMatrix4(o.matrixWorld.clone().invert()))
    flat||=mat.flatShading
    const cells=new Map(),vertex=new T.Vector3()
    const remap=new Uint32Array(position.count)
    const start=positions.length/3,counts=[]
    for(let i=0;i<position.count;i++){
      vertex.fromBufferAttribute(position,i).applyMatrix4(o.matrixWorld)
      const x=Math.round(vertex.x*grid),y=Math.round(vertex.y*grid),z=Math.round(vertex.z*grid)
      const key=x+128*y+16384*z
      let k=cells.get(key)
      if(k===undefined){
        k=positions.length/3
        cells.set(key,k)
        positions.push(0,0,0)
        counts.push(0)
        const c=mat.color
        if(color&&mat.vertexColors)colors.push(c.r*color.getX(i),c.g*color.getY(i),c.b*color.getZ(i))
        else colors.push(c.r,c.g,c.b)
        glow.push(mat.emissive.r,mat.emissive.g,mat.emissive.b)
      }
      counts[k-start]++
      positions[3*k]+=vertex.x
      positions[3*k+1]+=vertex.y
      positions[3*k+2]+=vertex.z
      remap[i]=k
    }
    for(let i=0;i<counts.length;i++){
      const k=(i+start)*3
      for(let j=0;j<3;j++)positions[k+j]/=counts[i]
    }
    const idx=geometry.index?.array
    for(let i=0;i<(idx?.length??position.count);i+=3){
      const a=remap[idx?idx[i]:i],b=remap[idx?idx[i+1]:i+1],c=remap[idx?idx[i+2]:i+2]
      if(a!==b&&b!==c&&a!==c)indices.push(a,b,c)
    }
  })
  const geometry=new T.BufferGeometry()
  geometry.setIndex(indices)
  geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3))
  geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  geometry.setAttribute('glow',new T.Float32BufferAttribute(glow,3))
  geometry.computeVertexNormals()
  const material=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,flatShading:flat})
  transition(material,band)
  return {geometry,material,band,dispose(){geometry.dispose();material.dispose()}}
}

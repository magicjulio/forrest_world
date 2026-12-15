import * as T from 'three'
import {build} from './insel.js'
import {readCSV} from './daten.js'
import {touchControls} from './touch.js'

const $=id=>document.getElementById(id)
const canvas=$('world'),menu=$('menu'),hud=$('hud'),atlas=$('atlas')
const camera=new T.PerspectiveCamera(70,1,.04,250)
camera.rotation.order='YXZ'
const keys=new Set()
let renderer,world,collection,plants={},playing=false,started=false,target=null
let frameId,previous=0,seconds=0,step=0,noticeUntil=0,drag=false
const touch=touchControls(canvas,()=>playing,look)
const mobile=touch.enabled
let audio,volume,timer
const fmt=n=>n.toLocaleString('de-DE')

for(let i=0;i<16;i++){
  const mote=document.createElement('b'),size=Math.random()*2.9+1
  mote.style.cssText=`top:${20+Math.random()*83}%;left:${Math.random()*100}%;width:${size}px;height:${size}px;animation-delay:-${Math.random()*16}s;animation-duration:${3+Math.random()*6}s`
  $('sky').append(mote)
}
function note(freq,duration=2,level=.05){
  if(!audio||audio.state!=='running')return
  const osc=audio.createOscillator(),gain=audio.createGain(),now=audio.currentTime
  osc.frequency.value=freq
  gain.gain.setValueAtTime(0,now)
  gain.gain.linearRampToValueAtTime(level,now+.12)
  gain.gain.exponentialRampToValueAtTime(.0001,now+duration)
  osc.connect(gain).connect(volume);osc.start();osc.stop(now+duration)
}
$('audio').onclick=async()=>{
  if(!audio){
    audio=new AudioContext()
    volume=audio.createGain();volume.gain.value=.5;volume.connect(audio.destination)
  }
  const enabled=!document.body.classList.contains('audible')
  if(enabled){
    await audio.resume()
    let i=0
    const bells=()=>{
      if(i%4===0)note([146.83,110,130.81,98][(i/4)%4],10,.08)
      note([440,659.26,587.33,880,392,293.66,523.25][Math.floor(Math.random()*7)],4,.038)
      i++
    }
    bells();timer=setInterval(bells,1900)
  }else{clearInterval(timer);await audio.suspend()}
  document.body.classList.toggle('audible',enabled)
  $('audio').title=enabled?'Ton ausschalten':'Ton einschalten'
  $('audio').setAttribute('aria-label',$('audio').title)
}
$('full').hidden=!document.fullscreenEnabled
$('full').onclick=async()=>{
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  }catch{$('message').textContent='Vollbild ist in diesem Browser nicht verfügbar.'}
}

function resize(){
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
  const budget=mobile?Math.sqrt(1000000/(innerWidth*innerHeight)):1600/innerWidth
  renderer?.setPixelRatio(Math.min(devicePixelRatio,1.5,budget))
  renderer?.setSize(innerWidth,innerHeight,false)
}
window.addEventListener('resize',resize)
let staticCatalog=null
const found=new Set()
let source=null,stamp=null,checking=false,generation=0
function home(){
  camera.position.set(0,world.ground(0,16.9)+1.62,16.9)
  camera.rotation.set(.075,0,0,'YXZ')
  step=0
}
async function catalog(){
  if(staticCatalog)return staticCatalog
  let response=await fetch('modelle.json',{cache:'no-store'})
  if(response.status===404)response=await fetch('Modelle/?stand=1',{cache:'no-store'})
  if(!response.ok)throw Error('Modellordner nicht erreichbar.')
  if(response.headers.get('content-type')?.includes('application/json')){
    const data=await response.json()
    if(data.static)staticCatalog=data
    if(!Array.isArray(data))return data
    return {models:Object.fromEntries(data.map(name=>[name,null]))}
  }
  // Also work with the directory listing of python -m http.server.
  const list=new DOMParser().parseFromString(await response.text(),'text/html')
  const files=[...list.links].map(a=>decodeURIComponent(a.getAttribute('href').split('/').pop()))
    .filter(name=>name.endsWith('.glb')).map(name=>name.slice(0,-4))
  return {models:Object.fromEntries(files.map(name=>[name,null]))}
}
async function load(upload,live=false){
  if(live&&(staticCatalog&&world||checking||document.hidden))return
  const run=++generation
  checking=true
  if(!live){
    $('message').textContent=''
    $('enter').disabled=$('load').disabled=true
  }
  let next
  try{
    const index=await catalog()
    const standard=index.default||'Plants_of_Julius.csv'
    const signature=JSON.stringify([index.models,index.sizes,upload?null:[standard,index.csv]])
    if(live&&stamp===signature)return
    let text
    if(upload)text=upload.content??await upload.text()
    else{
      const file=await fetch(standard,{cache:'no-store'})
      if(!file.ok)throw Error(standard+' fehlt. Bitte eine CSV laden.')
      text=await file.text()
    }
    const data=readCSV(text,Object.keys(index.models))
    if(run!==generation)return
    if(!renderer){
      renderer=new T.WebGLRenderer({canvas,antialias:!mobile,powerPreference:'high-performance'})
      resize()
    }
    const progress=n=>{
      if(!live&&generation===run)$('enter').firstElementChild.textContent='Wald lädt · '+n+' / '+data.counts.size
    }
    progress(0)
    next=await build(data.counts,index.models,world?.assets,{mobile,progress})
    if(run!==generation){next.dispose(world?.assets);return}
    const resume=live&&world
    world?.dispose(next.assets)
    world=next;collection=data;source=upload?{name:upload.name,content:text}:null;stamp=signature
    if(resume){
      for(const name of found)if(!data.counts.has(name))found.delete(name)
      if(!data.counts.has(target))target=null
      if(playing)info('Der Wald ist gewachsen.')
    }else{
      home();found.clear()
      started=false;target=null;noticeUntil=0
      $('notice').replaceChildren()
      $('enter').firstElementChild.textContent='Wald betreten'
    }
    $('message').textContent=''
    $('filename').textContent=upload?.name||standard
    $('count').textContent=fmt(data.counts.size)+(data.counts.size===1?' Baumart':' Baumarten')
    $('sessions').textContent=fmt(data.total)+(data.total===1?' Sitzung':' Sitzungen')
    world.update(camera,seconds)
    if(atlas.open)journal()
    renderer.render(world.scene,camera)
  }catch(e){
    if(run!==generation)return
    console.error(e)
    $('message').textContent=(!renderer && /WebGL/.test(e.message))?'Bitte WebGL 2 und Hardwarebeschleunigung aktivieren.':e.message
    if(!world)$('count').textContent='Wald nicht verfügbar'
  }finally{
    if(run===generation){
      checking=false
      $('enter').firstElementChild.textContent=started?'Weitergehen':'Wald betreten'
      $('enter').disabled=!world
      $('load').disabled=false
    }
  }
}
$('load').onclick=()=>$('file').click()
$('file').onchange=e=>{
  const file=e.target.files[0]
  e.target.value=''
  if(file)load(file)
}
fetch('pflanzen.json').then(r=>r.json()).then(data=>plants=data).catch(()=>{})
load(null)
setInterval(()=>load(source,true),15000)
window.addEventListener('focus',()=>load(source,true))

function info(text,title=''){
  $('notice').replaceChildren()
  if(title){
    const strong=document.createElement('strong')
    strong.textContent=title;$('notice').append(strong)
  }
  $('notice').append(text)
  noticeUntil=seconds+3.6
}
function lock(){
  try{
    const fallback=()=>info('Zum Umsehen die Maus gedrückt halten und ziehen.')
    if(!canvas.requestPointerLock)return fallback()
    canvas.requestPointerLock()?.catch(fallback)
  }catch{info('Zum Umsehen die Maus gedrückt halten und ziehen.')}
}
function enter(){
  if(!world||playing)return
  if(atlas.open)atlas.close()
  menu.hidden=true;hud.hidden=false;playing=true
  previous=performance.now()
  if(!started)info('Folge dem goldenen Pfeil zum ersten Baum.')
  started=true
  if(!touch.enabled)lock()
  frameId=requestAnimationFrame(frame)
}
function pause(book=false){
  cancelAnimationFrame(frameId)
  playing=false;keys.clear();drag=false;touch.reset()
  document.exitPointerLock?.()
  hud.hidden=true;menu.hidden=book
  $('enter').firstElementChild.textContent='Weitergehen'
  if(book)journal()
}
function returnHome(){
  home();target=null;touch.reset();info('Zurück am Waldeingang.')
}
$('home').onclick=returnHome
$('enter').onclick=enter
$('stop').onclick=()=>pause()
$('journal').onclick=()=>pause(true)
$('close').onclick=enter
atlas.oncancel=e=>{e.preventDefault();atlas.close();pause()}
document.addEventListener('pointerlockchange',()=>{
  if(!document.pointerLockElement&&playing)pause()
})
window.addEventListener('blur',()=>{if(playing)pause()})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()})
window.addEventListener('keydown',e=>{
  if(atlas.open && e.code==='KeyB'&&!e.repeat)return enter()
  if(!playing)return
  if(e.code==='Escape')pause()
  else if(e.code==='KeyB'&&!e.repeat)pause(true)
  else if(e.code==='KeyH'&&!e.repeat)returnHome()
  else keys.add(e.code)
})
window.addEventListener('keyup',e=>keys.delete(e.code))
canvas.onmousedown=()=>drag=true
window.addEventListener('mouseup',()=>drag=false)
document.addEventListener('mousemove',e=>{
  if(!playing||(!document.pointerLockElement&&!drag))return
  look(e.movementX*.00235,e.movementY*.00235)
})
function look(dx,dy){
  camera.rotation.y-=dx
  camera.rotation.x=T.MathUtils.clamp(camera.rotation.x-dy,-1.45,1.5)
}
function journal(){
  $('entries').replaceChildren()
  $('guide').textContent='Wähle einen Baum als Ziel für deinen Kompass.'
  const goals=destinations()
  Array.from(collection.counts.keys()).sort().forEach((name,i)=>{
    const t=goals.get(name)
    const button=document.createElement('button')
    const label=document.createElement('span'),sub=document.createElement('small')
    if(!found.has(t.name))button.className='unknown'
    if(plants[t.name]){
      const img=new Image()
      img.src=plants[t.name].webp;img.alt='';button.append(img)
    }
    label.textContent=found.has(t.name)?t.name:'Unbekannt · '+(i+1)
    sub.textContent=found.has(t.name)?sessionText(t):Math.round(distance(t))+' m entfernt'
    label.append(sub);button.append(label)
    button.onclick=()=>{target=t.name;enter()}
    $('entries').append(button)
  })
  if(!atlas.open)atlas.showModal()
}
const distance=t=>Math.hypot(camera.position.x-t.x,camera.position.z-t.z)
function sessionText(t){
  const n=collection.counts.get(t.name)
  return fmt(n)+(n===1?' Sitzung':' Sitzungen')+' · '+fmt(t.h)+' m'
}
function destinations(){
  const goals=new Map(world.homes)
  for(const t of world.trees){
    if(distance(t)<distance(goals.get(t.name)))goals.set(t.name,t)
  }
  return goals
}
function explore(){
  let nearest=Infinity,next=null
  const goals=destinations()
  for(const [name,t] of goals){
    if(found.has(name)&&target!==name)continue
    const d=distance(t)
    if(d<Math.min(4.2,1.9+t.h)){
      if(target===name)target=null
      if(!found.has(name))world.celebrate(t,seconds)
      found.add(name)
      info(sessionText(t),name)
      note(523.25);setTimeout(()=>note(659.25),140);setTimeout(()=>note(784),280)
    }else if(!found.has(name)&&d<nearest){nearest=d;next=t}
  }
  const n=collection.counts.size
  $('progress').textContent=found.size+' / '+n+' entdeckt'
  const goal=goals.get(target)||next
  $('compass').hidden=!goal
  if(goal){
    const p=camera.position
    const angle=Math.atan2(goal.x-p.x,p.z-goal.z)+camera.rotation.y
    $('compass').firstElementChild.style.transform='rotate('+angle+'rad)'
    $('compass').lastElementChild.textContent=Math.ceil(distance(goal))+' m'
  }
  if(seconds>noticeUntil)$('notice').replaceChildren()
  else if(found.size===n&&!$('notice').textContent.includes('vollständig'))$('notice').append(' · Waldbuch vollständig!')
}
function move(dt){
  const active=k=>Number(keys.has(k))
  const forward=active('KeyW')-active('KeyS')+touch.forward,side=active('KeyD')-active('KeyA')+touch.side
  const yaw=camera.rotation.y,c=Math.cos(yaw),s=Math.sin(yaw)
  const speed=(active('ShiftLeft')||active('ShiftRight')||touch.sprint?7:3.7)*dt/Math.max(1,Math.hypot(side,forward))
  const p=camera.position
  p.x+=(side*c-forward*s)*speed;p.z-= (forward*c+side*s)*speed
  for(const t of world.trees){
    if(t.h<1||Math.abs(t.x-p.x)>1.12||Math.abs(t.z-p.z)>1.12)continue
    const d=distance(t)
    const clearance=Math.min(1.12,t.h*.2)
    if(d<clearance&&d>0){
      p.x=t.x+(p.x-t.x)*clearance/d;p.z=t.z+(p.z-t.z)*clearance/d
    }
  }
  if(side||forward)step+=speed*2.7*Math.hypot(side,forward)
  p.y=world.ground(p.x,p.z)+1.62+.035*Math.sin(step)
}
function frame(now){
  if(!playing)return
  const dt=Math.max(0,Math.min(.5,(now-previous)/1000))
  previous=now;seconds+=dt
  const steps=Math.ceil(dt/.05)
  for(let i=0;i<steps;i++)move(dt/steps)
  world.update(camera,seconds)
  explore()
  renderer.render(world.scene,camera)
  frameId=requestAnimationFrame(frame)
}

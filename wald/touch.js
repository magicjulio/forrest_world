// Pointer capture keeps walking and looking independent even if fingers cross.
export function touchControls(canvas,playing,look){
  const stick=document.getElementById('stick'),knob=document.getElementById('knob')
  const state={side:0,forward:0,sprint:false,reset,enabled:false}
  let walk=null,pan=null
  function mode(touch){
    state.enabled=touch
    document.documentElement.classList.toggle('touch',touch)
  }
  mode(navigator.maxTouchPoints>0||matchMedia('(pointer: coarse)').matches)
  document.addEventListener('pointerdown',e=>{
    if(!playing())mode(e.pointerType!=='mouse')
  },true)
  function stop(){
    walk=null
    state.forward=state.side=0
    state.sprint=false
    knob.style.transform=''
    stick.classList.remove('moving')
  }
  function reset(){
    stop();pan=null
  }
  function update(e){
    if(walk?.id===e.pointerId){
      const x=e.clientX-walk.x,y=e.clientY-walk.y
      const length=Math.hypot(x,y),amount=Math.min(1,length/walk.radius)
      const factor=amount>.1?(amount-.1)/(.9*length):0
      state.side=x*factor
      state.forward=-y*factor
      state.sprint=length>walk.radius*1.35
      knob.style.transform='translate('+state.side*walk.radius+'px,'+(-state.forward*walk.radius)+'px)'
    }else if(pan?.id===e.pointerId){
      const sensitivity=2.7/Math.min(800,Math.max(360,innerWidth))
      look((e.clientX-pan.x)*sensitivity,(e.clientY-pan.y)*sensitivity)
      pan.x=e.clientX;pan.y=e.clientY
    }
  }
  function begin(e){
    if(!playing()||e.pointerType==='mouse')return
    mode(true)
    const onStick=e.currentTarget===stick
    if(onStick||e.clientX<innerWidth*.42&&e.clientY>innerHeight*.38){
      if(walk)return
      const box=stick.getBoundingClientRect()
      walk={id:e.pointerId,x:onStick?box.left+box.width/2:e.clientX,
        y:onStick?box.top+box.height/2:e.clientY,radius:box.width*.34}
      stick.classList.add('moving')
    }else{
      if(pan)return
      pan={id:e.pointerId,x:e.clientX,y:e.clientY}
    }
    e.preventDefault()
    e.currentTarget.setPointerCapture(e.pointerId)
    update(e)
  }
  function end(e){
    if(e.pointerId===walk?.id)stop()
    if(e.pointerId===pan?.id)pan=null
  }
  for(const el of [canvas,stick]){
    el.addEventListener('pointerdown',begin)
    el.addEventListener('pointermove',update)
    for(const event of ['pointerup','pointercancel','lostpointercapture'])el.addEventListener(event,end)
  }
  window.addEventListener('orientationchange',reset)
  return state
}

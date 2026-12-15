// Run with Node.js 22.7+ via node tests/wachstum.mjs
import assert from 'node:assert/strict'
import {forest,ground,SIZE} from '../wald/wachstum.js'
import {readCSV} from '../wald/daten.js'

const {counts}=readCSV('Tree Type\nA\nA\nB\nC\nD\nMissing',['A','B','C','D'])
const heights={A:8,B:8,C:4,D:.5}
const species=[...counts].map(([name,count])=>({name,count,h:heights[name],width:.5}))
const world=forest(species)
assert.equal(world.homes.size,4)
for(const [name,home] of world.homes){
  const tile=world.tile(Math.floor(home.x/SIZE),Math.floor(home.z/SIZE))
  assert.deepEqual(tile.find(t=>t.name===name&&t.home),home)
}
const reversed=forest([...species].reverse())
for(const [i,j] of [[0,0],[-13,4],[101,-350]]){
  assert.deepEqual(world.tile(i,j),reversed.tile(i,j))
}
for(const t of [...world.tile(-1,0),...world.tile(0,0)]){
  assert.ok(Math.hypot(t.x,t.z-16.9)>Math.min(4.2,1.9+t.h))
}
const total={A:0,B:0,C:0,D:0}
for(let i=-25;i<25;i++)for(let j=-25;j<25;j++){
  for(const t of world.tile(i,j)){
    assert.equal(t.y,ground(t.x,t.z))
    assert.equal(Math.floor(t.x/SIZE),i)
    assert.equal(Math.floor(t.z/SIZE),j)
    total[t.name]++
  }
}
// A has twice as many sessions as B, C is half as tall, D is 1/16 as tall.
for(const [name,ratio] of [['A',2],['C',2],['D',16]]){
  assert.ok(Math.abs(total[name]/total.B/ratio-1)<.08,JSON.stringify(total))
}
for(const type of species){
  const single=forest([type])
  assert.ok(single.tile(-55,35).every(t=>t.name===type.name))
}
console.log('Wachstum und Verteilung geprüft',total)

// Mixed ground cover retains the weight ratio, has individual orientations
// and includes both isolated plants and neighbours of different species.
const undergrowth=forest([
  {name:'Clover',h:.32,count:2,width:.4},
  {name:'Flower',h:.64,count:2,width:.6}
])
const numbers={Clover:0,Flower:0}
let solitary=0,mixed=0
for(let i=10;i<110;i++){
  const plants=undergrowth.tile(i,10)
  assert.equal(new Set(plants.map(t=>t.angle)).size,plants.length)
  for(const t of plants){
    numbers[t.name]++
    const near=plants.filter(p=>p!==t&&Math.hypot(p.x-t.x,p.z-t.z)<1.5)
    if(!near.length)solitary++
    if(near.some(p=>p.name!==t.name))mixed++
  }
}
assert.ok(Math.abs(numbers.Clover/numbers.Flower-2)<.2)
assert.ok(solitary>200&&mixed>200)
console.log('Unterwuchs geprüft',{numbers,solitary,mixed})

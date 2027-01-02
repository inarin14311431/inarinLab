// Reproduce X-STRAND. Run with Node 24 and a read-only udonarium_lily checkout.
// node engine-replay.cjs path/to/udonarium_lily
const path = require('node:path')
const assert = require('node:assert/strict')
if (!process.argv[2]) throw Error('Pass the local path of udonarium_lily')
const dir = path.resolve(process.argv[2], 'tools/meimei-lab/source/shared')
function read(name) {
  const source=require('node:fs').readFileSync(path.join(dir, name),'utf8')
  const sandbox={module:{exports:{}}}
  require('node:vm').runInNewContext(source,sandbox,{filename:name, timeout:3000})
  return sandbox.module.exports
}
const { StrandMotion } = read('strand-dynamics.js')
const profiles = read('strand-profiles.js')
function simulate(profile, fps) {
  const sim = new StrandMotion(profiles[profile]).reset()
  let maxRoot=0, maxSegmentError=0, maxTip=0, endTip=0
  const trace=[]
  for (let i=1; i<=6*fps; ++i) {
    const t=i/fps, a=t<4 ? Math.PI*t : 0
    sim.advance(45*Math.sin(a), 15*Math.sin(2*a), 1/fps, .54, .48)
    const sample=[]
    endTip=0
    for(const {points} of sim.guides) {
      const dist=p=>Math.hypot(p.x-p.ax, p.y-p.ay)
      maxRoot=Math.max(maxRoot, dist(points[0]))
      for(let j=1;j<points.length;j++){
        const p=points[j], b=points[j-1]
        maxSegmentError=Math.max(maxSegmentError, Math.abs(Math.hypot(p.x-b.x,p.y-b.y)-p.len))
      }
      endTip=Math.max(endTip,dist(points.at(-1)))
      sample.push(points.at(-1).x, points.at(-1).y)
    }
    if (i%(fps/30)===0) {
      maxTip=Math.max(maxTip,endTip)
      trace.push(sample)
    }
  }
  assert.equal(maxRoot,0)
  assert(maxSegmentError<1e-8 && maxTip>0 && Number.isFinite(maxTip))
  assert.equal(trace.length,180)
  return { profile, fps, guides:sim.guides.length, maxRoot, maxSegmentError, maxTip, endTip, trace }
}
const results=[]
for (const profile of ['siramo','meimei']) {
  const base=simulate(profile,120).trace
  for(const fps of [30,60,120]){
    const {trace,...m}=simulate(profile,fps)
    let worst=0
    for (let i=0;i<base.length;i++) for(let j=0;j<base[i].length;j+=2) {
      worst=Math.max(worst,Math.hypot(trace[i][j]-base[i][j],trace[i][j+1]-base[i][j+1]))
    }
    results.push({...m, maxTipDifferenceVs120:worst})
  }
}
console.log(JSON.stringify(results,null,2))

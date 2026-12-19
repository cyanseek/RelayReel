const test=require('node:test'),assert=require('node:assert/strict')
const {film,read,replay,brief}=require('../site/relay.js')
const at=Date.parse('2026-01-01T00:00:00Z'),hash='a'.repeat(64)
const e=(id,user,body,h=id)=>{
  const t=new Date(at+h*3600000).toISOString()
  return {id,user:{login:'user'+user,id:user,type:'User'},body,created_at:t,updated_at:t}
}
const a=e(1,1,'/claim'), b=e(2,2,'/claim')
const submit='/submit https://example.org/test.mp4 '+hash+' original\nSource: own vector drawings'
const c=e(3,1,submit), d=e(4,film.owner,'/accept 3 '+hash)
test('first claim wins and expires at 48h',()=>{
  assert.equal(replay([a,b],at+3*3600000).by,1)
  assert.equal(replay([a,b],at+49*3600000).stage,'open')
  assert.equal(replay([a,e(2,2,'/claim',49)],at+50*3600000).by,2)
  assert.equal(replay([a,e(2,1,'/release'),e(3,2,'/claim')],at+4*3600000).by,2)
})
test('review binds submitter, source, owner, comment and exact digest',()=>{
  assert.equal(replay([a,b,c,d]).stage,'accepted')
  assert.equal(replay([a,e(2,2,submit)],at+3*3600000).stage,'claimed')
  for (const invalid of [submit.split('\n')[0],submit.replace('https','file'),submit.replace('original','maybe')])
    assert.equal(replay([a,e(2,1,invalid)],at+3*3600000).stage,'claimed')
  for(const invalid of [e(4,1,d.body),e(4,film.owner,'/accept 2 '+hash),e(4,film.owner,'/accept 3 '+'b'.repeat(64))])
    assert.equal(replay([a,b,c,invalid]).stage,'review')
  assert.equal(replay([a,c,e(4,film.owner,'/revise 3 '+hash)],at+6*3600000).stage,'claimed')
})
test('ignore edited claims, quoted text and bots',()=>{
  for(const invalid of [{...a,updated_at:b.updated_at},{...a,body:'> /claim'},{...a,user:{id:1,type:'Bot'}}])
    assert.equal(replay([invalid],at+2*3600000).stage,'open')
  assert.throws(()=>replay([b,a]))
})
test('walk pages, do not show availability on API failures',async()=>{
  const rows=Array.from({length:100},(_,i)=>e(i+1,1,'/review'))
  let n=0
  const s=await read(film.shots[0],async()=>({ok:true,json:async()=>++n===1?rows:[e(101,1,'/claim'),e(102,1,submit)]}))
  assert.equal(s.stage,'review')
  await assert.rejects(read(film.shots[0],async()=>({ok:false,status:403})))
})
test('each shot has distinct instructions for three roles',()=>{
  const jobs=film.shots.flatMap(s=>['review','board','clip'].map(m=>brief(s,m)))
  assert.equal(new Set(jobs).size,9)
})

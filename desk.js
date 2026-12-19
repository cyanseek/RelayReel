'use strict'
const {film,read,brief}=Relay
const $=id=>document.getElementById(id)
let active=0,mode='board',loop=false,until=0
const states=new Map()
const stage={open:'可认领',claimed:'制作中',review:'待审片',accepted:'已通过',unknown:'去 GitHub 核对',waiting:'读取中'}
const video=document.querySelector('video')
const two=n=>String(n).padStart(2,'0')
const cards=film.shots.map((s,i)=>{
  const el=document.createElement('button')
  el.innerHTML='<span></span><b></b><em></em>'
  el.children[0].textContent=s.id+'   /   00:'+two(i*4)+' – 00:'+two(i*4+4)
  el.children[1].textContent=s.name
  el.onclick=()=>{active=i;loop=false;video.pause();update()}
  $('shots').append(el)
  return el
})
function update(){
  const s=film.shots[active], state=states.get(s.id)
  cards.forEach((card,i)=>{
    card.setAttribute('aria-pressed',i===active)
    const a=states.get(film.shots[i].id)
    card.lastChild.textContent=stage[a?.stage||'waiting']
  })
  $('time').textContent=s.id+'   /   '+s.cue
  $('start').textContent=s.in
  $('end').textContent=s.out
  $('beat').textContent=s.beat
  $('title').textContent=s.name
  $('owner').textContent=state?.login?'@'+state.login+' · '+stage[state.stage]+(state.until?' · 到期 '+new Date(state.until).toLocaleString():''):''
  document.querySelectorAll('[data-key]').forEach(b=>b.setAttribute('aria-pressed',mode===b.dataset.key))
  $('help').textContent=({board:'给出四个关键画面。文字即可，不占成片名额。',clip:'仅在确认名额后开始制作。交稿前核对 96 帧与来源。',review:'看完四秒，指出一个接缝和一个可行的改法。'})[mode]
  $('task').value=brief(s,mode)
  $('link').href='https://github.com/'+film.repo+'/issues/'+s.issue
  $('link').textContent=mode==='clip' && state?.stage==='open'?'去评论 /claim ↗':'去镜头讨论 ↗'
  $('info').textContent=''
}
async function refresh(){
  $('sync').disabled=true
  $('status').textContent='正在读取 GitHub 公开评论…'
  await Promise.all(film.shots.map(async s=>{
    try {states.set(s.id,await read(s,fetch,AbortSignal.timeout(10000)))}
    catch {states.set(s.id,{stage:'unknown'})}
  }))
  const offline=[...states.values()].filter(s=>s.stage==='unknown').length
  $('status').textContent=offline?'有 '+offline+' 条记录暂时读不到，请打开对应镜头讨论核对。':'GitHub 评论 · '+new Date().toLocaleTimeString()+' 已核对。交稿前请刷新。'
  $('sync').disabled=false
  update()
}
$('sync').onclick=refresh
$('copy').onclick=async()=>{
  try {await navigator.clipboard.writeText($('task').value);$('info').textContent='已复制。贴给你的 Agent 即可，认领另需去 GitHub 评论。'}
  catch {$('task').focus();$('task').select();$('info').textContent='任务已选中，请手动复制。'}
}
$('preview').onclick=async()=>{
  video.scrollIntoView({block:'center',behavior:'smooth'})
  video.currentTime=active*4
  until=active*4+4
  loop=true
  try{await video.play()}catch{loop=false;$('info').textContent='请直接点播放器播放。'}
}
video.ontimeupdate=()=>{if(loop&&video.currentTime>=until){video.pause();loop=false}}
video.onpause=()=>{loop=false}
document.querySelectorAll('[data-key]').forEach(b=>b.onclick=()=>{mode=b.dataset.key;update()})
update()
refresh()

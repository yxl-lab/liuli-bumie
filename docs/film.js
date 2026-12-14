'use strict';
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const pad = n => String(n).padStart(2, '0');
const scenes = [
  ['展柜余光',0,'玻璃柜里的白象，眼里映出一簇窑火。'],
  ['窑边验釉',15,'窑门打开，师傅捧起刚出窑的砖，转向窗边看这一抹绿。'],
  ['门券合缝',35,'沿着白象的耳缘，镜头从作坊切到脚手架。工匠翻腕，把砖压入拱门。'],
  ['九重初见',54,'沿门券抬头，飞檐、风铎和塔刹依次从院里的银杏后露出来。'],
  ['秦淮灯影',92,'天色暗下来。沿着一盏灯向后退，灯连成一圈，再变成河上的倒影。'],
  ['今夜长干',135,'同一条摄影机轨迹上，明代的琉璃檐渐渐变成今日的玻璃塔。']
];
const titles = [...scenes.map(s=>s[0]), ...scenes.map(s=>s[0]),'藏在象耳里的切点','让手指先松开','让龙纹多停一会儿','釉色入夜','从一盏灯到九层塔','秦淮两岸的古今','透过玻璃看塔心','从灰模到定版','两版八组原速对照','玻璃幕墙独立机位','日檐 · 原生 24 帧','日檐 · 原生 60 帧'];
const files=titles.map((name,i)=>{
  const n=i+1, code=pad(n), ext=n<=6?'png':n<=19?'jpg':'mp4';
  const time=['02:30','00:51','00:12','00:06','00:06'][n-20];
  return {n,name,code,ext,time,src:'album/'+code+'.'+ext,poster:'images/'+(n<=6?'c':'m')+code+'.jpg'};
});
const groups=[[1,6],[7,12],[13,19],[20,24]];
const toggler=$('#toggle');
function menu(show){
  toggler.setAttribute('aria-expanded',show);
  toggler.setAttribute('aria-label',show?'收起导航':'展开导航');
  $('#nav').classList.toggle('open', show);
}
toggler.onclick=()=>menu(toggler.getAttribute('aria-expanded')!=='true');
document.addEventListener('click',e=>{if(!toggler.contains(e.target))menu(false)});
const shots=['秦淮灯影','九重初见','展柜余光'];
let hero=0;
function poster(dir){
  hero=(hero+dir+shots.length)%shots.length;
  const index=hero, layers=$$('.art img'), next=layers[index];
  const flip=()=>{
    if(hero!==index)return;
    layers.forEach(el=>el.classList.toggle('on',el===next));
    $('.index em').textContent=pad(index+1);
    $('.index .line i').style.transform='translateX('+(100*index)+'%)';
    $('.shotname').textContent=shots[index];
  };
  if(!next.hasAttribute('src'))next.src=next.dataset.src;
  if(next.complete&&next.naturalWidth)flip();else next.onload=flip;
}
$('.arrows .prev').onclick=()=>poster(-1);
$('.arrows .next').onclick=()=>poster(1);
function swipe(el,callback){
  let x=0,y=0;
  el.addEventListener('touchstart',e=>{x=e.touches[0].clientX;y=e.touches[0].clientY},{passive:true});
  el.addEventListener('touchend',e=>{
    const dx=e.changedTouches[0].clientX-x,dy=e.changedTouches[0].clientY-y;
    if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*2)callback(dx<0?1:-1);
  },{passive:true});
}
swipe($('#film'),poster);
const range=$('.compare input');
function slide(v){
  $('.compare').style.setProperty('--pos',v+'%');
  range.setAttribute('aria-valuetext','概念图 '+v+'%，三维成片 '+(100-v)+'%');
}
range.oninput=()=>slide(+range.value);
function scene(i){
  const [title,start,body]=scenes[i],id=pad(i+1);
  for(const [key,path,alt] of [['still','f','三维成片'],['concept','c','概念图']]){
    const image=$('.compare .'+key);
    image.src='images/'+path+id+'.jpg';
    image.alt=title+' · '+alt;
  }
  $$('.chapters button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
  $('#scene-text').textContent=body;
  $('#scene-play').dataset.start=start;
  $('#scene-play span').textContent='从 '+pad(Math.floor(start/60))+':'+pad(start%60)+' 看这一幕';
  range.value=50;slide(50);
}
scenes.forEach(([name],i)=>{
  const b=document.createElement('button');
  b.innerHTML='<small>'+pad(i+1)+'</small>'+name;
  b.onclick=()=>scene(i);
  $('.chapters').append(b);
});
scene(0);
function gallery(i){
  $$('.filters button').forEach((b,k)=>b.setAttribute('aria-pressed',k===i));
  const root=$('#gallery'),[first,last]=groups[i];
  root.classList.toggle('tall',i===1||i===2);
  root.replaceChildren();
  files.slice(first-1,last).forEach(f=>{
    const b=document.createElement('button');
    b.className='piece';
    b.dataset.no=f.code;
    b.innerHTML='<span><img loading="lazy" src="'+f.poster+'" alt="">'+(f.time?'<i><svg><use href="#play"/></svg></i>':'')+'</span><div><small>'+f.code+'</small>'+f.name+'<small>'+(f.time||f.ext.toUpperCase())+'</small></div>';
    b.onclick=()=>openFile(f.n);
    root.append(b);
  });
}
$$('.filters button').forEach((b,i)=>b.onclick=()=>gallery(i));
gallery(0);
const dialog=$('#viewer'),player=$('#screen'),photo=$('#enlarge');
let active=0;
function clearMedia(){
  player.pause(); player.onloadedmetadata=null; player.onerror=null;
  player.removeAttribute('src');player.removeAttribute('poster');player.load();player.hidden=true;
  photo.hidden=true;photo.removeAttribute('src');
}
function openFile(n,start=0){
  active=n;
  clearMedia();
  const f=n?files[n-1]:{src:'media/liuli.mp4?v=990272bc',name:'琉璃不灭',time:'02:30',ext:'mp4',poster:'images/poster.jpg'};
  $('#viewer-title').textContent=(n?f.code+'　':'')+f.name;
  $('#count').textContent=n?pad(n)+'　/　24':'1080p　·　24 fps　·　普通话　·　中文字幕';
  $('#back').hidden=$('#forward').hidden=!n;
  const save=$('#save');
  save.href=f.src;
  save.download=n?f.code+'_琉璃不灭_'+f.name+'.'+f.ext:'琉璃不灭_1080p.mp4';
  save.setAttribute('aria-label',n?'下载原文件':'下载 1080p 影片');
  $('#save span').textContent=save.getAttribute('aria-label');
  if(!dialog.open)dialog.showModal();
  if(f.time){
    player.hidden=false;
    player.poster=f.poster;
    player.onloadedmetadata=()=>{if(start)player.currentTime=start};
    player.onerror=()=>{$('#count').textContent='播放中断，请下载后用本机播放器打开。'};
    player.src=f.src;
    player.play().catch(()=>{});
  }else{
    photo.hidden=false;photo.src=f.src;photo.alt=f.name;
  }
}
function step(dir){if(active)openFile((active-1+dir+24)%24+1)}
$('#back').onclick=()=>step(-1);$('#forward').onclick=()=>step(1);
swipe(photo,step);
$('#dismiss').onclick=()=>dialog.close();
// A queued close event can arrive after another clip has opened.
dialog.addEventListener('close',()=>{if(!dialog.open)clearMedia()});
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape')menu(false);
  if(dialog.open && e.target!==player && active){
    if(e.key==='ArrowLeft')step(-1);
    if(e.key==='ArrowRight')step(1);
  }
});
$$('[data-start]').forEach(b=>b.onclick=e=>{e.preventDefault();openFile(0,Number(b.dataset.start))});
function deepLink(){
  const match=location.hash.match(/^#item-(\d{2})$/);
  if(match&&+match[1]>=1&&+match[1]<=24){
    const n=+match[1];
    gallery(groups.findIndex(([a,b])=>a<=n&&n<=b));
    $('#album').scrollIntoView({behavior:'instant'});
    openFile(n);
    history.replaceState(null,'','#album');
  }
}
window.addEventListener('hashchange',deepLink);
deepLink();
function watchLink(){
  if(location.hash==='#watch'){
    openFile(0);
    history.replaceState(null,'','#film');
  }
}
window.addEventListener('hashchange',watchLink);
watchLink();

'use strict';

const {history: archive, now, future, today} = window.ART;
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
const shortDate = new Intl.DateTimeFormat('en-US', {month:'short', day:'numeric', year:'numeric', timeZone:'UTC'});
const pretty = day => shortDate.format(new Date(day));
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');

const page = $('.page'), graphs = $('.graphs'), dialog = $('dialog');
let brands, library, table, first, last, tracks, category;
const homeColors = ['#8742fd','#fce101','#ff7833'];
const media = window.MEDIA || {};
const mediaKeys = ['firstMetric','secondMetric','thirdMetric'];
const isLanguage = () => category==='language';
let at = 0, effort = 'highest', primary = 0, frame, metrics, rows;
let moving = false, messageTimer;
const isSmall = () => innerWidth<=900 && innerHeight>540 && !(innerWidth>640 && innerHeight<=700);
const minimal = () => innerWidth<=640 || innerHeight<=540;
const isFiction = row => row.date>today;
const dayDiff = (a,b) => (Date.parse(a)-Date.parse(b))/86400000;
const metricInfo = {
  score: ['Intelligence','Artificial Analysis Intelligence Index · Higher is better','Index · Higher is better'],
  time:  ['Time per Task','Inference time (minutes) per Intelligence Index task · Lower is better','Minutes · Lower is better'],
  cost:  ['Cost per Task','Weighted average cost (USD) per Intelligence Index task · Lower is better','USD · Lower is better'],
  speed: ['Speed','Output tokens per second · Higher is better','Tokens/s · Higher is better'],
  price: ['Price','Blended price (USD) per 1M tokens · Lower is better','USD / 1M · Lower is better']
};
const unit = {score:'', time:' min',cost:'',speed:' tok/s',price:' / 1M'};
function format(key,value,precise=false){
  if(value==null) return '—';
  const spec=frame.charts?.[mediaKeys.indexOf(key)];
  if(spec){
    const digits=spec.decimals??(spec.format==='percent'||spec.format==='decimal'?1:0);
    const amount=value.toFixed(precise&&spec.format==='usd'?2:digits);
    if(spec.format==='percent')return amount+'%';
    if(spec.format==='usd')return '$'+amount;
    return amount;
  }
  if(key==='score') return precise ? value.toFixed(value>99.9?5:2) : String(Math.round(value));
  if(key==='time') return value.toFixed(1);
  if(key==='speed') return String(Math.round(value));
  return '$'+value.toFixed(value<.1?3:2);
}

function makeTimeline(mode) {
  const base = archive.map(entry => ({...entry}));
  base.push({day:today, rows:now[mode], version:'5.1.1'});
  const pool = now[mode].slice();
  for (const event of future) {
    pool.splice(event.place-1,0,event[mode]);
    pool.pop();
    base.push({day:event.day, rows:pool.slice()});
  }
  return indexLeaders(base);
}
function indexLeaders(base){
  let reign, previous;
  for (const item of base) {
    const leader = item.rows[0];
    if (reign?.model.slug!==leader.slug){
      if(reign) previous = {...reign, days:dayDiff(item.day,reign.since)};
      reign = {model:leader,since:item.day};
    } else reign = {...reign,model:leader};
    item.since = reign.since;
    item.previous = previous;
  }
  return base;
}
const languageTracks = {highest:makeTimeline('highest'),api:makeTimeline('api')};
function prepareCategory(key){
  category=key;
  const data=media[key];
  brands={...window.ART.brands,...data?.brands};
  library=data?Object.values(data.models):window.ART.library;
  table=new Map(library.map(row=>[row.slug,row]));
  if(data){
    const frames=data.frames.map(snap=>{
      const merged=new Map();
      const series=snap.series.map((list,i)=>list.map(([slug,value,ci])=>{
        if(!merged.has(slug)){
          const model=table.get(slug);
          merged.set(slug,{...model,name:snap.names?.[slug]||model.name,ci:{}});
        }
        const row=merged.get(slug);
        row[mediaKeys[i]]=value;
        row.ci[mediaKeys[i]]=ci;
        return row;
      }));
      return {day:snap.day, rows:[...merged.values()], series, charts:snap.charts||data.charts};
    });
    tracks={highest:indexLeaders(frames),api:frames};
  }else tracks=languageTracks;
  first=-tracks.highest.findIndex(item=>item.day===today);
  last=tracks.highest.length+first-1;
}
const charts = homeColors.map((marker,i)=>{
  const el = $('#chart').content.firstElementChild.cloneNode(true);
  graphs.append(el);
  el.style.setProperty('--marker',marker);
  const expand = () => {
    if(isSmall() && primary!==i){ primary=i; draw(false); }
    else showChart(metrics[i]);
  };
  $('h2 button',el).onclick=expand;
  el.onclick=e=>{ if(isSmall() && primary!==i && !e.target.closest('button')) expand(); };
  return {el, plot:$('.plot',el), series:$('.series',el), nodes:new Map()};
});

function setHeadings(){
  if(frame.charts){
    frame.charts.forEach((spec,i)=>{
      metricInfo[mediaKeys[i]]=[spec.title,spec.caption,spec.short||spec.caption];
      unit[mediaKeys[i]]='';
    });
  }
  metrics = frame.charts?mediaKeys:frame.day<'2026-06-15'?['score','speed','price']:['score','time','cost'];
  charts.forEach(({el},i)=>{
    const key=metrics[i], [title,long,short]=metricInfo[key];
    const secondary=isSmall() && i!==primary;
    el.style.setProperty('--marker',frame.charts?.[i].color||homeColors[i]);
    el.classList.toggle('long-title',title.length>15);
    el.classList.toggle('has-ci',frame.series?.[i].some(r=>r.ci[key])||false);
    el.classList.toggle('main-chart',!secondary);
    el.classList.toggle('secondary',secondary);
    $('h2 span',el).textContent=title;
    $('h2 button',el).title=secondary?'Expand '+title:'View all '+title+' rankings';
    const brief = innerHeight<=540 || (secondary && (minimal()||category==='speech')) || (isSmall() && innerWidth<390 && key!=='score');
    $('.caption>span',el).textContent=brief?short:long;
    $('.legend',el).hidden = !isLanguage() || at!==0 && !frame.rows.some(row=>row.checkered);
  });
  rows = Object.fromEntries(metrics.map((key,i)=>{
    if(frame.series)return [key,frame.series[i]];
    const direction = key==='score'||key==='speed'?-1:1;
    return [key,frame.rows.filter(r=>r[key]!=null).sort((a,b)=>direction*(a[key]-b[key]))];
  }));
}

const measure = document.createElement('canvas').getContext('2d');
function labelLayout(name, font, maxWidth, step){
  const text = name.replace(' (Adaptive Reasoning, Max Effort)',' (max)').replace(' (Adaptive Reasoning)',' (adaptive)').replace(' (Reasoning)',' (reasoning)');
  const width = s => measure.measureText(s).width;
  measure.font = font+'px Suisse, Arial';
  // Hyphenated release names are common in the speech leaderboards.
  const words=text.split(' ').flatMap(word=>width(word)>maxWidth?word.split(/(?<=-)/):[word]);
  const phrase=(a,b)=>words.slice(a,b).join(' ').replaceAll('- ','-');
  let best = [text], longest = width(text);
  // Break only at spaces, keeping the full effort and version legible.
  if(longest>maxWidth*.89){
    for(let a=1;a<words.length;a++){
      const lines = [phrase(0,a), phrase(a)];
      const size = Math.max(...lines.map(width));
      if(size<longest) {best=lines;longest=size;}
    }
  }
  if(longest>maxWidth && step>font*2.9){
    for(let a=1;a<words.length-1;a++) for(let b=a+1;b<words.length;b++){
      const lines=[phrase(0,a),phrase(a,b),phrase(b)];
      const size=Math.max(...lines.map(width));
      if(size<longest) {best=lines;longest=size;}
    }
  }
  const size=Math.min(font, font*maxWidth/longest, step*.86/best.length);
  return {html:best.map(line=>'<span>'+esc(line)+'</span>').join(''),size};
}
function ceiling(key, max){
  if(frame.charts)return max*1.08;
  if(key==='score') return Math.min(110,Math.ceil(max*1.1/10)*10);
  if(key==='cost'||key==='price') return max*1.10;
  return Math.ceil(max*1.07/(max>20?10:2))*(max>20?10:2);
}
function createColumn(row, container){
  const node=document.createElement('button');
  node.type='button';
  node.className='column';
  node.dataset.slug=row.slug;
  node.innerHTML='<span class="bar"><b></b><i hidden></i></span><img alt="" draggable="false"><span class="name"></span>';
  const brand=brands[row.brand];
  node.style.setProperty('--brand',brand.color);
  $('img',node).src=brand.logo;
  node.onpointerenter=e=>{if(e.pointerType==='mouse' && !moving) highlight(node,e);};
  node.onpointermove=e=>{if(e.pointerType==='mouse' && !moving) highlight(node,e);};
  node.onpointerleave=clearHighlight;
  node.onfocus=()=>{if(node.matches(':focus-visible')) highlight(node);};
  node.onblur=clearHighlight;
  node.onclick=()=>showModel(row.slug);
  container.append(node);
  return node;
}
function plotChart(chart,index,animate,forward){
  const {el,plot,series,nodes}=chart;
  const key=metrics[index], secondary=isSmall() && index!==primary;
  const width=plot.clientWidth, height=plot.clientHeight;
  const currency=key==='cost'||key==='price'||frame.charts?.[index].format==='usd';
  const min = secondary ? (currency?27:24) : innerHeight<=540 ? 27 : 23;
  const limit = Math.max(4,Math.floor(width/min));
  const visible=rows[key].slice(0,limit);
  const step=width/Math.max(1,visible.length);
  const max=Math.max(0,...visible.map(r=>r[key]));
  // AA's Elo plots are zoomed around the relevant rating band.
  const elo=frame.charts && max>700 && !currency;
  const floor=elo?Math.max(0,Math.floor((Math.min(...visible.map(r=>r[key]))-210)/100)*100):0;
  const cap=elo?max-floor+Math.max(21,...visible.map(r=>r.ci?.[key]||0)):ceiling(key,max)||1;
  const labelsHeight=el.getBoundingClientRect().bottom - plot.getBoundingClientRect().bottom;
  const logo=secondary?14:clamp(labelsHeight*.146,11,16);
  const font=clamp(Math.min(step*.40,labelsHeight*.103),8,11.5);
  const maxName=Math.max(30,(labelsHeight-logo-(minimal()?23:29))*1.08);
  const widths=visible.map(row=>{
    const text=format(key,row[key]);
    const size=secondary ? 10 : clamp(Math.min(step*.405,labelsHeight*.115),9,12);
    measure.font=size+'px Suisse, Arial';
    return {text,size,width:measure.measureText(text).width};
  });
  if(secondary && minimal() && visible.length<rows[key].length){
    $('.caption>span',el).textContent='Top '+visible.length+' · '+metricInfo[key][2].split(' · ')[0];
  }
  const speed = moving?380:400;
  series.style.setProperty('--step',(100/Math.max(1,visible.length))+'%');
  series.style.setProperty('--logo',logo+'px');
  series.style.setProperty('--speed',animate?speed+'ms':'0ms');
  for(const [slug,node] of nodes){
    if(visible.some(r=>r.slug===slug)) continue;
    nodes.delete(slug);
    if(!animate){node.remove();continue;}
    node.classList.add('exit');
    node.setAttribute('aria-hidden','true');
    node.tabIndex=-1;
    node.style.transform='translate3d('+(Number(node.dataset.position)+(forward?1:-1))*100+'%,0,0)';
    setTimeout(()=>node.remove(),200);
  }
  visible.forEach((row, i)=>{
    const fresh=!nodes.has(row.slug);
    const node=nodes.get(row.slug) || createColumn(row,series);
    nodes.set(row.slug,node);
    node.dataset.position=i;
    const {text:label,size,width:measuredWidth}=widths[i];
    const h=100*(row[key]-floor)/cap;
    const whisker=$('.bar i',node);
    const ci=row.ci?.[key];
    whisker.hidden=!ci;
    if(ci)whisker.style.height=Math.max(4,2*ci*height/cap)+'px';
    const outside=currency || h*height/100 < 17;
    const packed=outside && [visible[i-1],visible[i+1]].some(neighbor=>
      neighbor && height*Math.abs(row[key]-neighbor[key])/cap < size*1.2);
    const numSize=size*Math.min(1,step*(outside?(packed?.94:1.08):.72)/measuredWidth);
    const brand=brands[row.brand];
    node.setAttribute('aria-label', (i+1)+'. '+brand.name+' · '+row.name+' · '+label+unit[key]);
    node.style.transform='translate3d('+Math.round(i*step)+'px,0,0)';
    node.style.setProperty('--h',h+'%');
    node.style.setProperty('--num',numSize+'px');
    $('.bar',node).classList.toggle('checker',!!row.checkered);
    node.classList.toggle('out',outside);
    $('b',node).textContent=label;
    if(!secondary){
      const safeWidth=i===0?Math.min(maxName,(plot.offsetLeft+step/2-font-5)*2.09):maxName;
      const layout=labelLayout(row.name,font,safeWidth,step);
      node.style.setProperty('--font',layout.size+'px');
      const name=$('.name',node);
      if(name.innerHTML!==layout.html) name.innerHTML=layout.html;
    }
    if(fresh && animate){
      const shift=forward?-1:1;
      node.animate([{transform:'translate3d('+Math.round((i+shift)*step)+'px,0,0)',opacity:0},{opacity:1,offset:.55},{transform:node.style.transform,opacity:1}],{duration:speed,easing:'cubic-bezier(.19,.77,.3,1)'});
      $('.bar',node).animate([{transform:'scaleY(.1)'},{transform:'scaleY(1)'}],{duration:speed,easing:'cubic-bezier(.17,.88,.32,1.06)'});
    }
  });
}
function draw(animate=true,forward=true){
  clearHighlight();
  setHeadings();
  charts.forEach((chart,i)=>plotChart(chart,i,animate&&!reduceMotion.matches,forward));
}

function clearHighlight(){
  graphs.classList.remove('focused');
  $$('.lit',graphs).forEach(node=>node.classList.remove('lit'));
  $('#tip').classList.remove('visible');
}
function highlight(node, event){
  if(node.classList.contains('exit') || dialog.open) return;
  const slug=node.dataset.slug;
  const row=frame.rows.find(r=>r.slug===slug);
  if(!row) return;
  const tip=$('#tip');
  if(!node.classList.contains('lit')){
    clearHighlight();
    graphs.classList.add('focused');
    charts.forEach(chart=>chart.nodes.get(slug)?.classList.add('lit'));
    tip.innerHTML='<strong>'+esc(row.name)+'</strong>'+metrics.map(key=>
      '<div><span>'+metricInfo[key][0]+'</span><b>'+format(key,row[key])+unit[key]+'</b></div>').join('');
    tip.classList.add('visible');
  }
  const rect=node.getBoundingClientRect();
  const x=event?.clientX??rect.right, y=event?.clientY??rect.top;
  tip.style.left=clamp(x-tip.offsetWidth/2,8,innerWidth-tip.offsetWidth-8)+'px';
  tip.style.top=clamp(y-tip.offsetHeight-14,8,innerHeight-tip.offsetHeight-8)+'px';
}

function story(node,kicker,model,body,animate){
  const title=isLanguage()?table.get(model.slug).name:model.name;
  if(animate && $('strong',node).textContent!==title && !reduceMotion.matches)
    node.animate([{opacity:.25,transform:'translateY(6px)'},{opacity:1,transform:'none'}],{duration:240});
  $('small',node).textContent=kicker;
  $('strong',node).textContent=title;
  $('span span',node).textContent=body;
  node.onclick=()=>showModel(model.slug,model);
}
function updateHeader(animate){
  $('#promos').hidden=at!==0;
  $('#records').hidden=at===0;
  if(!at) return;
  const leader=frame.rows[0], prev=frame.previous;
  const key=isLanguage()?'score':mediaKeys[0];
  const digits=isLanguage()?(leader.score>99.9?5:2):(frame.charts[0].format==='percent'?2:0);
  const gap=Math.abs(leader[key]-frame.rows[1][key]).toFixed(digits);
  const score=isLanguage()?leader.score.toFixed(digits):format(key,leader[key]);
  const suffix=frame.charts?.[0].format==='percent'?' percentage points':Number(gap)===1?' point':' points';
  const margin=Number(gap)?'Leads by '+gap+suffix:'Tied at the displayed precision';
  const label=at<0?(frame.version?'No. 1 · Index v'+frame.version:'No. 1 · Reconstructed'):frame.since===frame.day?'New No. 1':'No. 1';
  story($('#leader'), label+' · '+pretty(frame.day)+(at>0?' · Fiction':''), leader,
    score+' · '+margin,animate);
  if(prev){
    const days=prev.days===1?'1 day':prev.days+' days';
    story($('#runner'),'Previous No. 1',prev.model,at>0?'Held first place for '+days:'First seen at No. 1 on '+pretty(prev.since),animate);
  } else story($('#runner'),'No. 2',frame.rows[1],'Released '+pretty(frame.rows[1].date),animate);
  const mobileLine=at>0&&prev
    ?'Fiction · '+table.get(prev.model.slug).name+' lasted '+prev.days+(prev.days===1?' day.':' days.')
    :margin;
  $('#mobile-story').innerHTML='<span>No. 1</span> '+esc(table.get(leader.slug).name)+' · '+score+'<br>'+esc(mobileLine);
}

function updateControls(){
  page.dataset.era=at>0?'future':at<0?'past':'now';
  graphs.setAttribute('aria-label', 'Model comparisons on '+pretty(frame.day));
  $('#api').disabled=at<0;
  $('#api').title=at<0?'Archived charts only include the published settings':'Use the API default effort';
  $('#highest').setAttribute('aria-pressed',at<0||effort==='highest');
  $('#api').setAttribute('aria-pressed',at>=0&&effort==='api');
}
function render(pos, animate=true){
  const forward=pos>=at;
  at=pos;
  if($('#message').classList.contains('turn'))$('#message').textContent='';
  frame=tracks[effort][at-first];
  updateControls();updateHeader(animate);draw(animate,forward);
}

// Discrete, reversible movement. A fast fling queues multiple ranked releases.
// Queue length and frame rate are bounded so direction changes feel immediate.
let target=0, timer, stopped, residue=0, lastWheel=0, direction=0, lastBounce=-1000;
function bounce(sign){
  const t=performance.now();
  if(t-lastBounce<650) return;
  lastBounce=t;
  const hint=$('#message');
  const bounds=$('.toolbar').getBoundingClientRect();
  hint.style.top=innerWidth<641?Math.round(bounds.bottom-28)+'px':Math.round(bounds.top+bounds.height/2-18)+'px';
  hint.classList.add('turn');
  const action=matchMedia('(pointer:coarse)').matches?'Swipe':'Scroll';
  hint.textContent=sign===1?'↑ '+action+' back':'↓ '+action+' forward';
  clearTimeout(messageTimer);
  messageTimer=setTimeout(()=>$('#message').textContent='',1300);
  if(!reduceMotion.matches){
    graphs.animate([0,-10,5,-2,0].map(y=>({transform:'translateY('+y*sign+'px)'})),{duration:430,easing:'ease-out'});

  }
}
function idle(){
  clearTimeout(stopped);
  stopped=setTimeout(()=>moving=false,150);
}
function step(){
  timer=null;
  const gap=target-at;
  if(!gap){idle();return;}
  clearTimeout(stopped);moving=true;
  render(at+Math.sign(gap));
  if(at===first||at===last) bounce(Math.sign(gap));
  timer=setTimeout(step, Math.max(116,235-21*Math.abs(gap)));
}
function advance(n){
  if(!n)return;
  if(n*(target-at)<0){target=at; clearTimeout(timer); timer=null;}
  target=clamp(target+n,Math.max(first,at-6),Math.min(last,at+6));
  if(target===at && (at===first||at===last)) bounce(Math.sign(n));
  if(!timer) step();
}
function jump(pos,animate=true){
  clearTimeout(timer);timer=null;
  residue=0;direction=0;moving=false;
  target=clamp(pos,first,last);
  render(target,animate);
  if(target===last||target===first) bounce(Math.sign(target));
}
window.addEventListener('wheel',e=>{
  if(e.ctrlKey||e.metaKey||dialog.open||Math.abs(e.deltaX)>Math.abs(e.deltaY)||!e.deltaY)return;
  e.preventDefault();
  const t=performance.now(),sign=Math.sign(e.deltaY);
  const pixels=Math.abs(e.deltaY)*(e.deltaMode===1?28:e.deltaMode===2?400:1);
  // Hardware wheels produce isolated notches. Trackpads send long tails of
  // wheel events, so preserve part of the accumulated distance between gestures.
  if(sign!==direction){
    target=at;
    clearTimeout(timer);timer=null;
    idle();residue=80;
  }else if(t-lastWheel>360){
    residue=Math.max(65,residue*.75);
  }
  direction=sign;lastWheel=t;
  residue+=pixels;
  const distance=195;
  const count=Math.floor(residue/distance);
  residue%=distance;
  if(count) advance(sign*Math.min(count,6));
},{passive:false});
let touch=null;
page.addEventListener('touchstart',e=>{
  if(e.touches.length!==1){touch=null;return;}
  const pt=e.touches[0];
  touch={x:pt.clientX,y:pt.clientY,t:performance.now(),value:0,v:0,swipe:false};
},{passive:true});
page.addEventListener('touchmove',e=>{
  if(!touch||e.touches.length!==1) return;
  const pt=e.touches[0],t=performance.now();
  const delta=touch.y-pt.clientY;
  if(!touch.swipe && Math.abs(delta)<7) return;
  touch.swipe=true;
  if(e.cancelable)e.preventDefault();
  touch.v=.45*touch.v+.55*delta/Math.max(8,t-touch.t);
  touch.value+=delta;
  const n=Math.trunc(touch.value/82);
  if(n){advance(n);touch.value-=n*82;}
  touch.y=pt.clientY;touch.t=t;
},{passive:false});
page.addEventListener('touchend',()=>{
  if(touch?.swipe&&performance.now()-touch.t<90) advance(clamp(Math.round(touch.v*1.05),-3,3));
  touch=null;
});
page.addEventListener('touchcancel',()=>touch=null);
window.addEventListener('keydown',e=>{
  if(dialog.open||e.metaKey||e.ctrlKey||e.altKey) return;
  if(e.key===' ' && e.target.closest('button,a')) return;
  if(e.key==='/' ){e.preventDefault();openPanel('models');return;}
  const move={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1,PageDown:6,PageUp:-6}[e.key];
  if(move){e.preventDefault();advance(move);}
  else if(['Home','End',' ','0'].includes(e.key)){
    e.preventDefault();jump(e.key==='Home'?first:e.key==='End'?last:0);
  }
});

function switchCategory(key, day, onLoad=false){
  if(!Object.hasOwn(media,key))key='language';
  primary=0;
  for(const {el,series,nodes} of charts){
    nodes.clear();series.replaceChildren();
    if(!onLoad&&!reduceMotion.matches) el.animate([{opacity:.55,transform:'translateY(5px)'},{opacity:1,transform:'none'}],{duration:250});
  }
  prepareCategory(key);
  page.dataset.category=key;
  for(const button of $$('.categories [data-category]')){
    if(button.dataset.category===key)button.setAttribute('aria-current','true');
    else button.removeAttribute('aria-current');
  }
  $('.effort').hidden=!isLanguage();
  const pos=tracks.highest.findIndex(item=>item.day===day);
  jump(pos<0?0:pos+first,false);
  if(!onLoad&&location.protocol!=='file:'){
    const url=new URL(location.href);
    url.search='';
    if(!isLanguage())url.searchParams.set('category',category);
    window.history.replaceState(null,'',url);
  }
}
$('#home').onclick=()=>switchCategory('language');
for(const tab of $$('.categories [data-category]'))tab.onclick=()=>switchCategory(tab.dataset.category);
for(const mode of ['highest','api']) $('#'+mode).onclick=()=>{effort=mode; jump(at);};
let resizeFrame;
window.addEventListener('resize',()=>{
  cancelAnimationFrame(resizeFrame);
  resizeFrame=requestAnimationFrame(()=>{updateControls();draw(false);});
});

function init(){
  const params=new URLSearchParams(location.search);
  if(params.get('effort')==='api') effort='api';
  switchCategory(params.get('category')||'language',params.get('date'),true);
  document.fonts.ready.then(()=>draw(false));
}
init();

function popup(title,html){
  if(timer) jump(at,false);
  clearHighlight();
  $('#title').textContent=title;
  const body=$('#content');
  body.innerHTML=html;
  body.scrollTop=0;
  if(!dialog.open) dialog.showModal();
  for(const button of $$('[data-model]',body)) button.onclick=()=>showModel(button.dataset.model);
  for(const button of $$('[data-panel]',body)) button.onclick=()=>openPanel(button.dataset.panel);
  for(const link of $$('a',body)) external(link);
}
function browseDate(day){
  dialog.close();
  const index=tracks[effort].findLastIndex(entry=>entry.day<=day);
  jump(Math.max(index,0)+first);
}
function logo(row){
  return '<img src="'+esc(brands[row.brand].logo)+'" alt="">';
}
function modelButton(model,label,detail=''){
  return '<button class="row" data-model="'+esc(model.slug)+'">'+logo(model)+'<span>'+esc(model.name)+
    (detail?'<small>'+esc(detail)+'</small>':'')+'</span><span>'+esc(label)+'</span></button>';
}
function line(label,value){
  return '<div class="row"><span>'+esc(label)+'</span><span>'+esc(value)+'</span></div>';
}
function showChart(key){
  const info=metricInfo[key];
  const intro=at<0?(frame.version?'Reconstructed · Index v'+frame.version:'Reconstructed'):at>0?'Fictional leaderboard':'Homepage selection';
  const list=rows[key].map((r,i)=>modelButton(r,format(key,r[key])+unit[key],'#'+(i+1)+' · '+brands[r.brand].name));
  popup(info[0],'<p class="sub">'+pretty(frame.day)+' · '+intro+'</p><p>'+info[1]+'</p>'+list.join(''));
}
function showModel(slug,pastModel){
  const model=table.get(slug);
  const active=frame.rows.find(r=>r.slug===slug);
  const fictional=isFiction(model);
  const row=active||pastModel||model;
  const debut=tracks[effort].find(item=>item.rows.some(r=>r.slug===slug));
  let body='<p class="sub">'+logo(model)+esc(brands[model.brand].name)+' · '+
    (fictional?'Fictional release':!isLanguage()?'Model date':model.retired?'Archived release':'Released')+' '+pretty(model.date)+'</p>';
  if(active){
    body+='<p>'+pretty(frame.day)+(at<0?' · Reconstructed':at>0?' · Fiction':' · Homepage selection')+'</p>';
    body+=metrics.map(key=>{
      if(active[key]==null&&!isLanguage())return '';
      if(active[key]==null) return line(metricInfo[key][0],'Unavailable');
      const stamp=active[key+'Date'];
      const rank=rows[key].indexOf(active)+1;
      return line(metricInfo[key][0]+(stamp&&stamp!==frame.day?' · '+pretty(stamp):''),
        '#'+rank+'　'+format(key,active[key],true)+unit[key]+(active.ci?.[key]?' ±'+active.ci[key]:''));
    }).join('');
  } else if(!isLanguage()){
    const chart=debut.charts.findIndex((_,i)=>debut.series[i].some(r=>r.slug===slug));
    body+=line('First appearance',pretty(debut.day));
    body+=line(debut.charts[chart].title,'#'+(debut.series[chart].findIndex(r=>r.slug===slug)+1));
  } else if(fictional){
    body+=line('Debut rank','#'+model.debut);
    body+=line('Intelligence',format('score',debut.rows.find(r=>r.slug===slug).score,true));
  } else {
    if(model.rank)body+=line('Current Intelligence Index','#'+model.rank+' · '+model.score.toFixed(2));
    if(model.progressRank)body+=line('Progress Index at release','#'+model.progressRank+' of '+model.pool);
    if(!model.progressRank&&!model.rank)body+='<p>No index score was published for this model.</p>';
  }
  if(!fictional&&isLanguage()) body+='<p><a href="https://artificialanalysis.ai/models/'+encodeURIComponent(slug)+'">Model details on Artificial Analysis ↗</a></p>';
  if(active&&at<0&&frame.source) body+='<p><a href="'+esc(frame.source)+'">View the archived comparison ↗</a></p>';
  if(debut && debut.day!==frame.day) body+='<button class="go" id="jump-debut">See '+pretty(debut.day)+'</button>';
  popup(row.name,body);
  if($('#jump-debut')) $('#jump-debut').onclick=()=>browseDate(debut.day);
}
function showLibrary(){
  popup('Models','<div class="filter"><input id="query" type="search" autocomplete="off" placeholder="Search by model or company" aria-label="Search by model or company"><div id="count"></div></div><div id="results"></div>');
  const input=$('#query');
  const byDate=library.slice().sort((a,b)=>b.date.localeCompare(a.date));
  const renderList=()=>{
    const query=input.value.toLowerCase().trim().split(/\s+/);
    const hits=byDate.filter(r=>{
      const text=(r.name+' '+brands[r.brand].name+' '+r.brand+' '+r.date+(isFiction(r)?' fiction':'')).toLowerCase();
      return query.every(term=>text.includes(term));
    });
    hits.sort((a,b)=>Number(isFiction(a))-Number(isFiction(b)));
    const creators=new Set(hits.map(r=>r.brand)).size;
    $('#count').textContent=hits.length+(hits.length===1?' release':' releases')+' · '+creators+(creators===1?' creator':' creators');
    $('#results').innerHTML=hits.map(r=>modelButton(r,pretty(r.date),brands[r.brand].name+
      (isFiction(r)?' · Fiction':r.retired?' · Archived':''))).join('')||'<p>No matching models.</p>';
    $('#content').scrollTop=0;
  };
  $('#results').onclick=e=>{
    const banner=e.target.closest('[data-model]');
    if(banner)showModel(banner.dataset.model);
  };
  input.oninput=renderList;
  renderList();
  input.focus();
}
function openPanel(id){
  if(id==='models')return showLibrary();
  if(id?.startsWith('tab-')){dialog.close();switchCategory(id.slice(4));return;}
  if(id==='about'){
    popup('SOTA : Scroll of the Art',
      '<p class="sub">An independent artwork · 2026</p>'+
      '<p>How long does the best model in the world stay the best?</p>'+
      '<p>Scroll up to rewind a year of rankings. Scroll down to watch a fictional year of releases. Click the Artificial Analysis logo to return to the present.</p>'+
      '<p>The starting charts reproduce the <a href="https://artificialanalysis.ai/">Artificial Analysis</a> homepage on December 28, 2026. The older charts use published comparisons and archived readings. The index and the models under comparison change over time.</p>'+
      '<p>Earlier language charts show speed and token prices. From June 15, 2026 they show time and cost per task. Select a bar to see measurement dates.</p>'+
      '<p>Media history is reconstructed from available data and release dates. Some models first appear on approximate dates.</p>'+
      '<p>All later releases and their scores are invented. This artwork is unaffiliated with Artificial Analysis.</p>'+
      '<p><a href="data/year.csv" download>Download 2026 language models ↓</a></p>');
    return;
  }
  const links=id==='media'?$$('.categories [data-category]:not(#language)'):[$('#nav button[data-panel="models"]'),...$$('#nav a'),...$$('.categories [data-category]:not(#language)'),...$$('.actions a'),$('#nav button[data-panel="about"]')];
  popup(id==='media'?'Image, Speech, Video':'Artificial Analysis',links.map(el=>{
    const label='<span>'+esc(el.textContent)+'</span>';
    return el.href?'<a class="row" href="'+esc(el.href)+'">'+label+'<span>↗</span></a>':
      '<button class="row" data-panel="'+(el.dataset.panel||'tab-'+el.dataset.category)+'">'+label+'<span>→</span></button>';
  }).join(''));
}
function external(a){
  if(a.origin!==location.origin){
    a.target='_blank';
    a.rel='noopener noreferrer';
  }
}
$$('a').forEach(external);
$$('[data-panel]').forEach(el=>el.onclick=()=>openPanel(el.dataset.panel));
$('#close').onclick=()=>dialog.close();
dialog.addEventListener('click',e=>{
  if(e.target===dialog){
    const rect=dialog.getBoundingClientRect();
    if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)dialog.close();
  }
});
$('#share').onclick=async()=>{
  const url=new URL(location.href);
  url.searchParams.set('category',category);
  url.searchParams.set('date',frame.day);
  url.searchParams.set('effort',effort);
  try{
    await navigator.clipboard.writeText(url.href);
    $('#message').classList.remove('turn');
    $('#message').style.removeProperty('top');
    $('#message').textContent='Link copied · '+pretty(frame.day);
    clearTimeout(messageTimer);
    messageTimer=setTimeout(()=>$('#message').textContent='',1800);
  }catch{
    popup('Share this date','<input readonly value="'+esc(url.href)+'" aria-label="Link to this date">');
    $('#content input').select();
  }
};

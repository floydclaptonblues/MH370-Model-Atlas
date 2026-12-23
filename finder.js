/* Atlas Finder: a local search of the published Atlas. No model, no network request, no stored queries. */
(function(){
'use strict';
const D=window.MH370_FINDER;if(!D)return;const R=D.recs,MT=D.mach,M=D.meta;
const STOP=new Set('a an and are as at be been by can could did do does for from had has have how i if in into is it its me my of on or our so than that the their them then there these they this to was we were what when where which who why will with would you your about any all some each also not no yes still fly flew flown happen happened produce produced affect find found tell say'.split(' '));
const ARCS={1:'1825',2:'1941',3:'2041',4:'2141',5:'2241',6:'0011',7:'0019'},ARCT={};for(const k in ARCS)ARCT[ARCS[k]]=k;
const ORD={first:1,second:2,third:3,fourth:4,fifth:5,sixth:6,seventh:7,one:1,two:2,three:3,four:4,five:5,six:6,seven:7};
const SYN={viable:['accepted','compatible','possible','viable'],curved:['curved','curve','turn','course','single-course','two-turn','great-circle'],curve:['curve','turn','course'],bend:['turn'],straight:['straight','single-course','great-circle','course'],establish:['establish','show','constrain','origin'],download:['download','csv','data','table'],handshake:['handshake','exchange','log-on','contact','arc'],crash:['crash','impact'],plane:['aircraft','plane'],lrc:['lrc','long-range'],speed:['speed','mach'],tested:['tested','test','experiment'],endpoint:['endpoint','ending','position','final'],history:['history','flight','histories'],exhaustion:['exhaustion','flame-out','exhausted'],route:['route','path','track','course','single-course'],fit:['fit','match','accepted','timing'],debris:['debris','flaperon'],test:['test','tested','experiment','run'],windage:['windage','leeway','slip'],wave:['wave','stokes']};
function stem(w){if(w.length>5&&w.endsWith('ies'))return w.slice(0,-3)+'y';if(w.length>6&&w.endsWith('ing'))return w.slice(0,-3);if(w.length>5&&w.endsWith('ed'))return w.slice(0,-2);if(w.length>3&&w.endsWith('s')&&!w.endsWith('ss'))return w.slice(0,-1);return w}
Object.keys(SYN).forEach(k=>{const st=stem(k);if(!SYN[st])SYN[st]=SYN[k]});
function machKey(d){d=(d+'000').slice(0,3);return'm0'+d}
/* concept tokens shared by the index and the query: speeds, times and arc numbers */
function concepts(s,isQuery){const out=new Set();let m;
 const re1=/\b(?:mach|m)\s*(?:0)?\.(\d{2,3})\b/g;while((m=re1.exec(s)))out.add(machKey(m[1]));
 const re1b=/\b(?:mach|m)\s*0?\.(\d{2,3})\s*(?:–|-|to)\s*0?\.(\d{2,3})\b/g;while((m=re1b.exec(s))){out.add(machKey(m[1]));out.add(machKey(m[2]))}
 if(isQuery){const re2=/(?:^|[^\d.])0?\.([5-8]\d{1,2})\b/g;while((m=re2.exec(s)))out.add(machKey(m[1]))}
 const re3=/\b(\d{1,2}):(\d{2})(?::\d{2})?\b/g;while((m=re3.exec(s))){const t=m[1].padStart(2,'0')+m[2];out.add('t'+t);if(ARCT[t])out.add('arc'+ARCT[t])}
 if(isQuery){const re3b=/\b(1825|1941|2041|2141|2241|0011|0019)\b/g;while((m=re3b.exec(s))){out.add('t'+m[1]);out.add('arc'+ARCT[m[1]])}}
 const re4=/\b(?:arc|handshake|contact|ring)\s*#?\s*([1-7])\b|\b([1-7])(?:st|nd|rd|th)\s+(?:arc|handshake|contact|ring)\b|\b(first|second|third|fourth|fifth|sixth|seventh)\s+(?:arc|handshake|contact|ring)\b|\b(?:arc|handshake)\s+(one|two|three|four|five|six|seven)\b/g;
 while((m=re4.exec(s))){const n=m[1]||m[2]||ORD[m[3]]||ORD[m[4]];out.add('arc'+n);out.add('t'+ARCS[n])}
 return out}
function words(s){return(s.toLowerCase().replace(/[’']/g,'').replace(/[–—]/g,'-').match(/[a-z][a-z0-9-]*|\d+(?:\.\d+)?/g)||[]).filter(w=>!STOP.has(w)&&w.length>1).map(stem)}
function tokset(s,isQuery){const low=s.toLowerCase();const t=new Set(words(s));if(!isQuery)[...t].forEach(w=>{if(w.includes('-'))w.split('-').forEach(x=>{if(x.length>2&&!STOP.has(x))t.add(stem(x))})});concepts(low,isQuery).forEach(c=>t.add(c));return t}
/* index */
const F=R.map(r=>({title:tokset(r.title),main:tokset([r.q,r.res,r.rule,r.pop,r.lim,r.kind,r.cat].join(' ')),body:tokset(r.x||'')}));
const df=new Map();F.forEach(f=>{const all=new Set([...f.title,...f.main,...f.body]);all.forEach(t=>df.set(t,(df.get(t)||0)+1))});
const idf=t=>Math.log(1+R.length/(df.get(t)||0.5));
function search(q){const raw=q.trim();if(!raw)return null;const low=raw.toLowerCase();
 const qw=[...new Set(words(raw).flatMap(w=>w.includes('-')&&!/\d/.test(w)?w.split('-').filter(x=>x.length>2&&!STOP.has(x)).map(stem):[w]))],qc=[...concepts(low,true)];
 const terms=qw.filter(w=>!/^\d/.test(w)||(w.length>3&&!qc.length)).filter(w=>!(qc.length&&/^(mach|arc|0|\d\d)$/.test(w))).map(w=>({alts:[...new Set([w].concat((SYN[w]||[]).map(stem)))],w:idf(w)})).concat(qc.map(c=>({alts:[c],w:idf(c)+1.5,concept:true})));
 const known=terms.filter(t=>t.alts.some(a=>df.has(a)));
 const scored=[];
 R.forEach((r,i)=>{const f=F[i];let s=0,hit=0;for(const t of terms){let best=0;for(const a of t.alts){const w=f.title.has(a)?8:f.main.has(a)?3:f.body.has(a)?1.2:0;if(w>best)best=w}if(best){hit++;s+=best*t.w}}
  if(!hit)return;const cover=hit/terms.length;if(terms.length>1&&cover<0.6)return;if(r.title.toLowerCase().includes(low.replace(/\?$/,'')))s+=20;
  s*=(0.5+cover/2);if(r.t==='exp'||r.t==='grid')s*=1.25;if(r.t==='sec')s*=0.8;if(/Archived|Historical|Earlier/.test(r.kind))s*=0.85;scored.push([s,i])});
 scored.sort((a,b)=>b[0]-a[0]);
 return{terms,known,scored,qc,low}}
/* rendering */
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const kcls=k=>/Fast/.test(k)?'k-fast':/Historical|Earlier|Archived|Not run/.test(k)?'k-hist':/reference|read this|use this/i.test(k)?'k-ref':/check|analysis/i.test(k)?'k-check':'';
function links(r){const a=(r.links||[]).map(l=>'<a href="'+esc(l[1])+'"'+(l[1].startsWith('http')?' rel="noopener"':'')+'>'+esc(l[0])+'</a>');const rel=(r.related||[]).map(l=>'<a href="'+esc(l[0])+'">'+esc(l[1])+'</a>');return(a.length?'<div class="af-links"><b>'+(r.t==='ref'?'Source':'Data and method')+':</b> '+a.join(' ')+'</div>':'')+(rel.length?'<div class="af-links"><b>On this site:</b> '+rel.join(' ')+'</div>':'')}
function card(r){let h='<div class="af-card"><span class="af-kind '+kcls(r.kind)+'">'+esc(r.kind)+'</span>';
 if(r.t==='ref'){h+='<h3>'+esc(r.title)+'</h3><p>'+esc(r.q)+'</p>'+(r.lim?'<p class="af-foot">'+esc(r.lim)+'</p>':'')+links(r)}
 else if(r.t==='exp'||r.t==='grid'){h+='<h3><a href="'+esc(r.url)+'">'+esc(r.title)+'</a></h3><dl>'+(r.q?'<dt>Tested</dt><dd>'+esc(r.q)+'</dd>':'')+(r.res?'<dt>Result</dt><dd>'+esc(r.res)+'</dd>':'')+(r.pop?'<dt>Population</dt><dd>'+esc(r.pop)+'</dd>':'')+(r.rule?'<dt>Rule</dt><dd>'+esc(r.rule)+'</dd>':'')+(r.lim?'<dt>Limits</dt><dd>'+esc(r.lim)+'</dd>':'')+'</dl>'+links(r)}
 else{h+='<h3><a href="'+esc(r.url)+'">'+esc(r.title)+'</a></h3><p>'+esc(r.q)+(r.q.length>=300?'…':'')+'</p>'}
 return h+'</div>'}
function machCard(keys){let h='';for(const k of keys){const v='0.'+k.slice(2);const rows=[];for(const e in MT){const sp=MT[e].speeds[v];if(sp)rows.push([e,sp])}
  h+='<div class="af-card"><span class="af-kind">Speed lookup</span><h3>Mach '+v+' in the published experiments</h3>';
  if(!rows.length){const all=new Set();for(const e in MT)Object.keys(MT[e].speeds).forEach(s=>all.add(s));const near=[...all].sort((a,b)=>Math.abs(a-v)-Math.abs(b-v)).slice(0,4).sort();h+='<p>No published experiment used exactly Mach '+v+'. The nearest tested speeds are '+near.join(', ')+'. Nothing is interpolated between tested speeds.</p>'}
  else{h+='<p>'+rows.length+' published experiment'+(rows.length>1?'s':'')+' tested this speed. Each keeps its own rule, so the outcomes below are not on one scale.</p><table class="af-mach">';
   for(const[e,sp]of rows){const E=MT[e];h+='<tr><th><a href="'+esc(E.url)+'">'+esc(E.name)+'</a><br><span class="af-kind '+(E.engine==='fast model'?'k-fast':'')+'">'+esc(E.engine)+'</span></th><td>'+[...M.pri].filter(m=>sp[m]).map(m=>sp[m].toLocaleString('en')+' × '+esc(M.marks[m].replace(/^(Flight engine|Fast model): /,''))).join('; ')+'.<br><b>Its rule:</b> '+esc(E.rule)+'</td></tr>'}
   h+='</table><div class="af-links"><a href="flight-grid.html">Open the unified flight grid</a></div>'}
  h+='</div>'}return h}
function speedsOverview(){let h='<div class="af-card"><span class="af-kind">Speed lookup</span><h3>Speeds tested in the published experiments</h3><table class="af-mach"><tr><th>Experiment</th><th>Mach tested</th></tr>';
 for(const e in MT){const ks=Object.keys(MT[e].speeds).sort();h+='<tr><td><a href="'+esc(MT[e].url)+'">'+esc(MT[e].name)+'</a> ('+esc(MT[e].engine)+')</td><td>'+ks[0]+(ks.length>1?' to '+ks[ks.length-1]+' ('+ks.length+' values)':'')+'</td></tr>'}
 return h+'</table><p class="af-foot">Tested values only. Nothing is interpolated between them, and each experiment has its own rule.</p><div class="af-links"><a href="flight-grid.html">Open the unified flight grid</a></div></div>'}
const FOOT='<p class="af-foot">A flight that matches the satellite timing is consistent with it; that does not confirm the route. Counts of flights are not probabilities. Positions are model states, not established crash locations.</p>';
function render(q){const out=document.getElementById('af-res');const s=search(q);
 if(!s){out.innerHTML='';el.classList.remove('has-res');return}
 let h='';const refs=[],exps=[],pages=[];
 const loc=/\b(where|locat|crash site|crash location|wreck|found|find (the|mh)|position of)\b/.test(s.low)&&/\b(mh370|plane|aircraft|it|wreck|crash|9m-mro)\b/.test(s.low);
 const asked=/^(what|whats|how|why|define|explain|meaning|who|when)\b|\?\s*$|\b(mean|means|definition|stand for)\b/.test(s.low);const bare=s.low.replace(/[?.!]/g,'').trim();
 const refOK=r=>asked||(r.keys||[]).includes(bare);
 const nonref=s.scored.filter(x=>R[x[1]].t!=='ref'),rf=s.scored.filter(x=>R[x[1]].t==='ref'&&refOK(R[x[1]]));
 const top=nonref.length?nonref[0][0]:0,floor=Math.max(7,top*0.28);
 for(const[sc,i]of nonref){if(sc<floor)break;const r=R[i];if(r.t==='exp'||r.t==='grid'){if(exps.length<5)exps.push(r)}else if(pages.length<5)pages.push(r)}
 if(rf.length&&rf[0][0]>=Math.max(14,top*0.6))refs.push(R[rf[0][1]]);
 if(loc){const w=R.find(r=>r.id==='ref-where');refs.length=0;refs.push(w);exps.length=0;pages.length=0;['assessment.html','statements.html','crossing-and-endings.html','closing.html'].forEach(u=>{const r=R.find(x=>x.id===u);if(r)pages.push(r)})}
 const mk=s.qc.filter(c=>/^m0\d{3}$/.test(c));
 const overview=!mk.length&&/\b(mach|speed)s?\b/.test(s.low)&&/\b(which|what|range|tested|all|list)\b/.test(s.low);
 if(mk.length)h+='<div class="af-group">Speed</div>'+machCard(mk);
 if(overview)h+='<div class="af-group">Speed</div>'+speedsOverview();
 if(refs.length)h+='<div class="af-group">Reference</div>'+refs.map(card).join('');
 if(exps.length)h+='<div class="af-group">Research records ('+exps.length+')</div>'+exps.map(card).join('');
 if(pages.length)h+='<div class="af-group">'+(loc?'Assessments and their limits':'Pages and sections')+'</div>'+pages.map(card).join('');
 if(!h){const unk=s.terms.filter(t=>!t.alts.some(a=>df.has(a))).length;
  h='<div class="af-note"><b>Nothing in the published Atlas matches that.</b> Atlas Finder only returns material that is on this site, and it does not compose answers. '+(s.scored.length?'The closest pages are listed below.':'Try a term such as an experiment name, a time (22:41), an arc number, a Mach value, or one of the examples above.')+'</div>';
  if(s.scored.length)h+=s.scored.slice(0,3).map(x=>card(R[x[1]])).join('')}
 else h+=FOOT;
 out.innerHTML=h;out.scrollTop=0;el.classList.add('has-res')}
/* window */
const EX=['What are BTO and BFO?','What is the seventh arc?','Which Mach speeds were tested?','Did Mach 0.84 produce viable histories?','What happened at 22:41?','Can the aircraft fly a curved route and still fit?','How does fuel exhaustion affect the endpoint?','What did the long-range cruise tests find?','What can the debris-drift models establish?','Where can I download the flight results?'];
let el=null,opener=null,exStart=0;
function chips(){const c=document.getElementById('af-chips');c.innerHTML='';for(let i=0;i<5;i++){const t=EX[(exStart+i)%EX.length],b=document.createElement('button');b.type='button';b.className='af-chip';b.textContent=t;b.onclick=()=>{const inp=document.getElementById('af-q');inp.value=t;render(t);inp.focus()};c.appendChild(b)}}
function build(){el=document.createElement('aside');el.id='atlas-finder';el.className='af';el.setAttribute('role','dialog');el.setAttribute('aria-label','Atlas Finder');el.hidden=true;
 el.innerHTML='<div class="af-tb"><span>Atlas Finder</span><button type="button" id="af-x" aria-label="Close Atlas Finder">×</button></div><div class="af-body"><p class="af-intro">Ask a question about the research, find an experiment, or look up a technical term. Atlas Finder searches the published Model Atlas and its reference material. It does not generate new scientific conclusions.</p>'+
 '<form class="af-form" id="af-form" role="search"><input id="af-q" type="search" autocomplete="off" spellcheck="false" aria-label="Search the Atlas" placeholder="e.g. 22:41, arc 5, Mach .84, windage"><button type="submit">Search</button><button type="button" id="af-clear">Clear</button></form>'+
 '<div class="af-sugg"><b>Examples</b><div class="af-chips" id="af-chips"></div><button type="button" class="af-more" id="af-more" style="margin-top:4px">More examples</button></div>'+
 '<div class="af-res" id="af-res" aria-live="polite"></div><p class="af-foot">'+M.pages+' pages, '+M.sections+' sections, '+(M.research+M.grid)+' research records and '+M.reference+' reference answers indexed. Searches run in this page; nothing you type is sent anywhere.</p></div>';
 document.body.appendChild(el);chips();
 document.getElementById('af-x').onclick=close;document.getElementById('af-more').onclick=()=>{exStart=(exStart+5)%EX.length;chips()};
 document.getElementById('af-form').addEventListener('submit',e=>{e.preventDefault();render(document.getElementById('af-q').value)});
 document.getElementById('af-clear').onclick=()=>{const i=document.getElementById('af-q');i.value='';document.getElementById('af-res').innerHTML='';el.classList.remove('has-res');i.focus()};
 let tm=0;document.getElementById('af-q').addEventListener('input',e=>{clearTimeout(tm);const v=e.target.value;tm=setTimeout(()=>{if(v.trim().length>=3)render(v);else{document.getElementById('af-res').innerHTML='';el.classList.remove('has-res')}},220)});
 el.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();close()}})}
function open(btn){if(!el)build();opener=btn||opener;el.hidden=false;if(opener)opener.setAttribute('aria-expanded','true');document.getElementById('af-q').focus()}
function close(){if(!el)return;el.hidden=true;if(opener){opener.setAttribute('aria-expanded','false');opener.focus()}}
window.AtlasFinder={toggle:b=>{if(el&&!el.hidden)close();else open(b)},open,close,search,render};
})();

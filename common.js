const MH={};
MH.J=async u=>(await fetch(u)).json();
MH.css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
MH.groups=[
 ["Start here",[["index.html","Overview"],["statements.html","Statements and scope"]]],
 ["Data",[["canonical.html","Canonical data"],["reference.html","Reference map"],["night-cloud.html","Night cloud viewer"],["currents.html","Surface currents map"]]],
 ["Flight",[["flight-lab.html","Flight Dynamics Lab"],["flight-grid.html","Unified flight grid (preview)"],["flighthistories.html","Flight histories"],["cruise-blanket.html","Cruise blanket solve"],["mach076-077.html","Mach 0.76–0.77"],["mach080-084.html","Mach 0.80–0.84"],["lrc-cruise-climb.html","LRC cruise climb"],["check2241.html","The 22:41 measurement"],["crossing-and-endings.html","Crossing and endings"],["terminal.html","Terminal responses"],["doppler-terminal-reach.html","Doppler and terminal reach"],["southern-terminal-scenarios.html","Southern glide range"],["terminal-reach-demo.html","Terminal reach explorer"],["sdu-model.html","Satellite data unit model"],["arc7-demo.html","Arc 7 demonstration"]]],
 ["Drift",[["drift.html","Drift"],["drift2.html","Drift diagnostics"],["drift3.html","Forward transport"],["drift4.html","Four years"],["drift5.html","Debris source on arc 7"]]],
 ["Record",[["runs.html","Runs and models"],["evidence.html","Results and evidence"],["experiments.html","Experiment record"],["methods.html","Methods"]]],
 ["Archive",[["archive.html","Archive of attempts"],["closing.html","Closing report (October)"],["flight.html","Archived flight models"],["satcom.html","Satcom burst log (archived chapter)"],["northsouth.html","North–south comparison"],["map.html","Combined map (archived)"]]],
 ["About",[["about.html","About Ryan Hall"],["assessment.html","Ryan’s assessment"],["ai-role.html","A.I.'s Role"]]]
];
MH.sections=[];MH.groups.forEach(([g,ps])=>{MH.sections.push(g);ps.forEach(p=>MH.sections.push(p))});
MH.nav=function(cur){
 const nav=document.getElementById("nav");if(!nav)return;
 nav.innerHTML='<button type="button" class="ix-menu-toggle" aria-expanded="false" aria-controls="atlas-menu-links">Browse Atlas sections</button><div id="atlas-menu-links" class="ix-menu-links">'+MH.groups.map(([g,ps],i)=>{const on=ps.some(p=>p[0]===cur);return `<div class="ix-grp"><button type="button" class="ix-grp-btn${on?' cur':''}" aria-expanded="false" aria-controls="ix-grp-${i}">${g}</button><div class="ix-grp-panel" id="ix-grp-${i}">`+ps.map(([h,l])=>`<a href="${h}"${h===cur?' aria-current="page"':''}>${l}</a>`).join("")+'</div></div>'}).join("")+'</div>';
 const toggle=nav.querySelector('.ix-menu-toggle'),btns=[...nav.querySelectorAll('.ix-grp-btn')];
 const closeAll=x=>btns.forEach(b=>{if(b!==x)b.setAttribute('aria-expanded','false')});
 toggle.addEventListener('click',()=>toggle.setAttribute('aria-expanded',String(toggle.getAttribute('aria-expanded')!=='true')));
 btns.forEach(b=>{b.addEventListener('click',e=>{e.stopPropagation();closeAll(b);b.setAttribute('aria-expanded',String(b.getAttribute('aria-expanded')!=='true'))});
  b.addEventListener('mouseenter',()=>{if(btns.some(o=>o!==b&&o.getAttribute('aria-expanded')==='true')){closeAll(b);b.setAttribute('aria-expanded','true')}})});
 document.addEventListener('click',e=>{if(!nav.contains(e.target))closeAll()});
 nav.addEventListener('keydown',e=>{if(e.key!=='Escape')return;const open=btns.find(b=>b.getAttribute('aria-expanded')==='true');if(open){open.setAttribute('aria-expanded','false');open.focus()}else if(toggle.getAttribute('aria-expanded')==='true'){toggle.setAttribute('aria-expanded','false');toggle.focus()}});
};
MH.fit=function(c,h){const r=c.getBoundingClientRect(),d=Math.min(2,window.devicePixelRatio||1);c.width=Math.round(r.width*d);c.height=Math.round(h*d);c.style.height=h+"px";const x=c.getContext("2d");x.setTransform(d,0,0,d,0,0);return {x,w:r.width,h}};
MH.fmt=(v,d=0)=>v==null?"–":Number(v).toLocaleString("en",{maximumFractionDigits:d,minimumFractionDigits:d});
MH.hm=m=>{const h=Math.floor(m/60)%24,mi=Math.floor(m%60);return String(h).padStart(2,"0")+":"+String(mi).padStart(2,"0")};
MH.day=m=>m<1440?"7 Mar":"8 Mar";
// distance km
MH.km=(a,b,c,d)=>{const R=6371,r=Math.PI/180,dl=(d-b)*r,p1=a*r,p2=c*r;const h=Math.sin((p2-p1)/2)**2+Math.cos(p1)*Math.cos(p2)*Math.sin(dl/2)**2;return 2*R*Math.asin(Math.sqrt(h))};
// map
MH.Map=class{
 constructor(canvas,mask,view){this.c=canvas;this.mask=mask;this.view=view||[15,130,-60,15];this.layers={};this.h=480;this.hover=null;
  canvas.addEventListener("mousemove",e=>{const r=canvas.getBoundingClientRect();this.hover=this.inv(e.clientX-r.left,e.clientY-r.top);this.onhover&&this.onhover(this.hover)});
  canvas.addEventListener("mouseleave",()=>{this.hover=null;this.onhover&&this.onhover(null)});
  new ResizeObserver(()=>this.draw()).observe(canvas.parentElement)}
 setView(v){this.view=v;this.draw()}
 pt(lon,lat){const[b0,b1,b2,b3]=this.view;return[(lon-b0)/(b1-b0)*this.W,(b3-lat)/(b3-b2)*this.H]}
 inv(x,y){const[b0,b1,b2,b3]=this.view;return{lon:b0+x/this.W*(b1-b0),lat:b3-y/this.H*(b3-b2)}}
 draw(){const[b0,b1,b2,b3]=this.view;const r=this.c.getBoundingClientRect();const asp=(b3-b2)/((b1-b0)*Math.cos(((b2+b3)/2)*Math.PI/180));
  const W=Math.max(300,r.width),H=Math.max(260,Math.min(780,W*asp));const f=MH.fit(this.c,H);const x=f.x;this.W=W;this.H=H;
  x.fillStyle=MH.css("--panel");x.fillRect(0,0,W,H);
  // land
  const m=this.mask,D=m.D;x.fillStyle=MH.css("--land");
  for(let y=0;y<m.NY;y++){const lat=m.LA0+y*D;if(lat<b2-D||lat>b3+D)continue;const row=m.rows[y];let s=-1;
   for(let i=0;i<=m.NX;i++){const L=i<m.NX&&row[i]==="1";if(L&&s<0)s=i;if(!L&&s>=0){const lo0=m.LO0+s*D-D/2,lo1=m.LO0+i*D-D/2;if(lo1>b0&&lo0<b1){const p=this.pt(lo0,lat+D/2),q=this.pt(lo1,lat-D/2);x.fillRect(p[0],p[1],q[0]-p[0]+.6,q[1]-p[1]+.6)}s=-1}}}
  // grid
  x.strokeStyle=MH.css("--grid");x.fillStyle=MH.css("--muted");x.font="11px "+MH.css("--font-mono");x.lineWidth=1;
  const st=(b1-b0)>60?10:5;for(let lo=Math.ceil(b0/st)*st;lo<=b1;lo+=st){const p=this.pt(lo,b3);x.beginPath();x.moveTo(p[0],0);x.lineTo(p[0],H);x.stroke();x.fillText(lo+"°E",p[0]+3,H-4)}
  for(let la=Math.ceil(b2/st)*st;la<=b3;la+=st){const p=this.pt(b0,la);x.beginPath();x.moveTo(0,p[1]);x.lineTo(W,p[1]);x.stroke();x.fillText(Math.abs(la)+"°"+(la<0?"S":"N"),3,p[1]-3)}
  for(const k of Object.keys(this.layers)){const L=this.layers[k];if(L.on)L.draw(x,this)}
  x.strokeStyle=MH.css("--line");x.strokeRect(.5,.5,W-1,H-1)}
};
MH.L={
 arc:(A)=>({on:true,draw(x,m){x.strokeStyle=MH.css("--c3");x.lineWidth=2;x.beginPath();let st=false;for(const[lo,la]of A.lonlat){const p=m.pt(lo,la);if(!st){x.moveTo(p[0],p[1]);st=true}else x.lineTo(p[0],p[1])}x.stroke();x.lineWidth=1}}),
 density:(D,hpd)=>({on:true,hpd:!!hpd,draw(x,m){const h=D.cell_deg/2,mx=Math.max(...D.cells.map(c=>c[2]));const col=MH.css("--accent");x.fillStyle=col;
  for(const[la,lo,ms,hp]of D.cells){const p=m.pt(lo-h,la+h),q=m.pt(lo+h,la-h);x.globalAlpha=Math.min(.95,.12+.85*Math.sqrt(ms/mx));x.fillRect(p[0],p[1],q[0]-p[0]+.5,q[1]-p[1]+.5)}x.globalAlpha=1;
  if(this.hpd){x.strokeStyle=MH.css("--fg");x.lineWidth=.8;for(const[la,lo,ms,hp]of D.cells){if(hp>=1){const p=m.pt(lo-h,la+h),q=m.pt(lo+h,la-h);x.strokeRect(p[0],p[1],q[0]-p[0],q[1]-p[1])}}}
  const pk=D.cells.reduce((a,b)=>b[2]>a[2]?b:a);const p=m.pt(pk[1],pk[0]);x.strokeStyle=MH.css("--fg");x.lineWidth=2;x.beginPath();x.arc(p[0],p[1],7,0,6.3);x.stroke();x.fillStyle=MH.css("--fg");x.font="12px "+MH.css("--font-body");x.fillText("density peak "+Math.abs(pk[0])+"°S "+pk[1]+"°E",p[0]+10,p[1]+4);x.lineWidth=1}}),
 cand:(C)=>({on:true,draw(x,m){for(const c of C){const p=m.pt(c.lon,c.lat);x.beginPath();if(c.prior){x.strokeStyle=MH.css("--bad");x.lineWidth=2;x.moveTo(p[0]-6,p[1]-6);x.lineTo(p[0]+6,p[1]+6);x.moveTo(p[0]+6,p[1]-6);x.lineTo(p[0]-6,p[1]+6);x.stroke();x.lineWidth=1;continue}
   x.fillStyle=c.term==="True"?MH.css("--c1"):MH.css("--muted");x.globalAlpha=.85;x.arc(p[0],p[1],c.stable==="True"?4.5:3,0,6.3);x.fill();x.globalAlpha=1}}}),
 search:(S)=>({on:true,draw(x,m){x.setLineDash([5,3]);x.lineWidth=1.5;S.forEach((b,i)=>{x.strokeStyle=[MH.css("--c4"),MH.css("--c2"),MH.css("--c1")][i%3];const p=m.pt(b.lo0,b.la1),q=m.pt(b.lo1,b.la0);x.strokeRect(p[0],p[1],q[0]-p[0],q[1]-p[1])});x.setLineDash([]);x.lineWidth=1}}),
 radar:(P)=>({on:true,draw(x,m){for(const r of P){const p=m.pt(r.lon,r.lat);x.fillStyle=MH.css("--fg");x.beginPath();x.moveTo(p[0],p[1]-6);x.lineTo(p[0]+6,p[1]+5);x.lineTo(p[0]-6,p[1]+5);x.closePath();x.fill();x.font="12px "+MH.css("--font-body");x.fillText("IGARI last SSR 17:21 UTC",p[0]-60,p[1]-10)}}}),
 pts:(P,col,lab)=>({on:true,draw(x,m){for(const r of P){const p=m.pt(r.lon,r.lat);x.fillStyle=MH.css(col);x.beginPath();x.arc(p[0],p[1],5,0,6.3);x.fill();x.fillStyle=MH.css("--fg");x.font="12px "+MH.css("--font-body");x.fillText(r.l||lab,p[0]+8,p[1]+4)}}})
};
MH.SEARCH=[{n:"ATSB/Fugro 2014–2017",lo0:93,lo1:100,la0:-32,la1:-27},{n:"Ocean Infinity 2018",lo0:95,lo1:100,la0:-31,la1:-28},{n:"Ocean Infinity 2025–26",lo0:95,lo1:97,la0:-33,la1:-31}];
MH.legend=(items)=>items.map(([c,l])=>`<span style="display:inline-flex;align-items:center;gap:5px;margin-right:12px"><i style="width:10px;height:10px;border-radius:50%;background:${c};display:inline-block"></i>${l}</span>`).join("");

MH.arcPts=A=>{const p=[];for(let i=0;i<A.lonlat.length-1;i++){const[x1,y1]=A.lonlat[i],[x2,y2]=A.lonlat[i+1];for(let k=0;k<20;k++){const t=k/20;p.push([y1+(y2-y1)*t,x1+(x2-x1)*t])}}return p};
MH.arcDist=(P,la,lo)=>{let b=1e9;for(const q of P){const d=MH.km(la,lo,q[0],q[1]);if(d<b)b=d}return b};

MH.RING={la0:0.5327,lo0:64.3347,R:44.4701};
MH.L.ring=()=>({on:true,draw(x,m){const r=Math.PI/180,{la0,lo0,R}=MH.RING;x.strokeStyle=MH.css("--c3");x.setLineDash([2,4]);x.lineWidth=1.5;x.beginPath();let st=false;
 for(let b=0;b<=360;b+=0.5){const d=R*r,p0=la0*r,br=b*r;const p1=Math.asin(Math.sin(p0)*Math.cos(d)+Math.cos(p0)*Math.sin(d)*Math.cos(br));const l1=lo0*r+Math.atan2(Math.sin(br)*Math.sin(d)*Math.cos(p0),Math.cos(d)-Math.sin(p0)*Math.sin(p1));const P=m.pt(l1/r,p1/r);if(!st){x.moveTo(P[0],P[1]);st=true}else x.lineTo(P[0],P[1])}
 x.stroke();x.setLineDash([]);x.lineWidth=1}});
MH.L.box=(B,lab)=>({on:true,draw(x,m){const p=m.pt(B.lo0,B.la1),q=m.pt(B.lo1,B.la0);x.strokeStyle=MH.css("--bad");x.lineWidth=2;x.strokeRect(p[0],p[1],q[0]-p[0],q[1]-p[1]);x.fillStyle=MH.css("--fg");x.font="12px "+MH.css("--font-body");x.fillText(lab,p[0]+q[0]-p[0]+6,p[1]+14);x.lineWidth=1}});
MH.BTOBOX={lo0:53.449,lo1:55.793,la0:-44.158,la1:-43.284};

MH.L.finds=(F)=>({on:true,draw(x,m){for(const s of F.sites){const p=m.pt(s.lon,s.lat);x.beginPath();x.fillStyle=MH.css("--ok");x.strokeStyle=MH.css("--panel");x.lineWidth=1.5;const r=4.5+Math.min(4,s.items.length*.8);x.arc(p[0],p[1],r,0,6.3);x.fill();x.stroke();x.lineWidth=1}}});
MH.findNear=(F,m,h)=>{if(!h)return null;let best=null,bd=1e9;for(const s of F.sites){const p=m.pt(s.lon,s.lat),q=m.pt(h.lon,h.lat),d=Math.hypot(p[0]-q[0],p[1]-q[1]);if(d<bd){bd=d;best=s}}return bd<14?best:null};
MH.findText=s=>s?`${s.place} (${s.items.length}): `+s.items.map(i=>`#${i.id} ${i.desc} ${i.found}`).join("; "):"";

MH.L.flights=(A)=>({on:true,draw(x,m){const cols=["--c2","--c1","--c4"];A.forEach((f,i)=>{x.strokeStyle=MH.css(cols[i]);x.lineWidth=1.6;x.beginPath();f.track.forEach((q,j)=>{const p=m.pt(q[2],q[1]);j?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1])});x.stroke();
 const k=f.track.find(q=>q[0]>=f.cut_s);if(k){const p=m.pt(k[2],k[1]);x.fillStyle=MH.css(cols[i]);x.strokeStyle=MH.css("--fg");x.lineWidth=1;x.beginPath();for(let a=0;a<10;a++){const R=a%2?4:8,t=a*Math.PI/5-Math.PI/2;x.lineTo(p[0]+R*Math.cos(t),p[1]+R*Math.sin(t))}x.closePath();x.fill();x.stroke()}
 const l=f.track[f.track.length-1],p=m.pt(l[2],l[1]);x.strokeStyle=MH.css(cols[i]);x.beginPath();x.moveTo(p[0]-4,p[1]-4);x.lineTo(p[0]+4,p[1]+4);x.moveTo(p[0]+4,p[1]-4);x.lineTo(p[0]-4,p[1]+4);x.stroke();x.lineWidth=1})}});
MH.L.fwd=(F)=>({on:true,draw(x,m){x.lineWidth=1;F.forEach(r=>{const a=m.pt(r.arc_lon,r.arc_lat),b=m.pt(r.end_lon,r.end_lat);x.strokeStyle=MH.css("--muted");x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.stroke();x.fillStyle=MH.css("--ok");x.beginPath();x.arc(b[0],b[1],3.5,0,6.3);x.fill();x.fillStyle=MH.css("--fg");x.font="11px "+MH.css("--font-mono");x.fillText(Math.abs(r.arc_lat)+"S",a[0]+4,a[1]-3)})}});

MH.L.peaks=(R)=>({on:true,draw(x,m){const cols={shuffled_regions:"--c1",random_coast:"--c3",observed:"--c2"};for(const k of Object.keys(R)){x.fillStyle=MH.css(cols[k]);x.globalAlpha=.45;for(const q of R[k]){const p=m.pt(q.lon,q.lat);x.beginPath();x.arc(p[0],p[1],5.5,0,6.3);x.fill()}}x.globalAlpha=1;const p=m.pt(55.75,-35.25);x.strokeStyle=MH.css("--fg");x.lineWidth=2;x.beginPath();x.moveTo(p[0]-9,p[1]);x.lineTo(p[0]+9,p[1]);x.moveTo(p[0],p[1]-9);x.lineTo(p[0],p[1]+9);x.stroke();x.lineWidth=1;x.fillStyle=MH.css("--fg");x.font="12px "+MH.css("--font-body");x.fillText("original peak 35.25°S 55.75°E",p[0]+12,p[1]+16)}});

// Dated source-based record, rendered inside the existing pages; no new site root.
(function () {
  const page = location.pathname.split('/').pop() || 'index.html';
  if (!['index.html','satcom.html','flight.html','closing.html','northsouth.html'].includes(page)) return;
  if (document.querySelector('script[data-mh-research-record]')) return;
  const base = document.currentScript ? document.currentScript.src : document.baseURI;
  const script = document.createElement('script');
  script.src = new URL('src/research_record_20261016.js', base).href;
  script.defer = true;
  script.dataset.mhResearchRecord = '2026-10-16';
  document.head.append(script);
})();

/* Atlas console: presentation-only shell. One application window with a readout strip, a side
   rack and a status bar. It moves existing nodes; it does not change data, IDs or handlers. */
(() => {
  'use strict';
  const SECTIONS = MH.sections;
  const el = (tag, cls, html) => { const n = document.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html; return n; };
  function init() {
    const app = document.querySelector('body > .wrap'), nav = document.getElementById('nav');
    if (!app || !nav || app.querySelector('.ix-title')) return;
    const here = (nav.querySelector('[aria-current="page"]') || {}).textContent || document.title || 'Atlas';
    const file = location.pathname.split('/').pop() || 'index.html';
    const isFlightLab = file === 'flight-lab.html';
    const isMachStudy = file === 'mach080-084.html';
    const isLrcPilot = file === 'lrc-cruise-climb.html';
    const hasCatalogue = isFlightLab || isMachStudy || isLrcPilot;
    nav.setAttribute('aria-label', 'Atlas sections');
    const rest = [...app.children].filter(n => n !== nav);
    const title = el('header', 'ix-title', '<i aria-hidden="true"></i><span>MH370 Model Atlas — ' + here + '</span>');
    app.insertBefore(title, nav);
    const skip = el('a', 'ix-skip', 'Skip to page content'); skip.href = '#main-content'; app.insertBefore(skip, title);
    const catalogueSummary = legacy => isLrcPilot ?
      '<div class="ix-cap">LRC cruise-climb pilot · 22 November</div><div class="ix-ro">' +
      '<div><span>CONFIGS</span><output>24</output></div><div><span>ACCEPTED SIDES</span><output>10</output></div>' +
      '<div><span>RETAINED RECORDS</span><output>42</output></div><div><span>REPEATS RESOLVED</span><output>10</output></div></div>' : isMachStudy ?
      '<div class="ix-cap">Separate TASK042 experiment · 21 November</div><div class="ix-ro">' +
      '<div><span>ORIGINS</span><output>2</output></div><div><span>STARTING SPEEDS</span><output>5</output></div>' +
      '<div><span>SELECTED SAMPLES</span><output>10</output></div><div><span>CHECKS PASSED</span><output>20</output></div></div>' : legacy ?
      '<div class="ix-cap">Earlier terminal snapshot · de50a52</div><div class="ix-ro">' +
      '<div><span>ARRIVALS</span><output>22</output></div><div><span>CONFIGS</span><output>5,750</output></div>' +
      '<div><span>FLIGHT RECORDS</span><output>278</output></div><div><span>FINAL STATES</span><output>3,171</output></div></div>' :
      '<div class="ix-cap">16 November catalogue of 108 arrivals only</div><div class="ix-ro">' +
      '<div><span>ARRIVALS</span><output>108</output></div><div><span>CONFIGS</span><output>424</output></div>' +
      '<div><span>ACCEPTED FLIGHTS</span><output>266</output></div><div><span>CHECKS RESOLVED</span><output>218</output></div></div>';
    const catalogueStatus = legacy => isLrcPilot ?
      '<span><i class="lamp green"></i>Pilot run: complete</span><span><i class="lamp"></i>Checks: resolved</span>' +
      '<span><i class="lamp amber"></i>Powered at 00:19: control only</span><span><i class="lamp green"></i>22:41: compared</span><span><i class="lamp amber"></i>23:14: diagnostic</span><span><i class="lamp"></i>Aircraft located: no</span>' : isMachStudy ?
      '<span><i class="lamp green"></i>Bounded search: complete</span><span><i class="lamp amber"></i>Starting fuel: assumed</span>' +
      '<span><i class="lamp"></i>Numerical checks: passed</span><span><i class="lamp"></i>Fit acceptance: not certified</span>' : legacy ?
      '<span><i class="lamp green"></i>Earlier catalogue: frozen</span><span><i class="lamp"></i>Viewer: display-only</span>' +
      '<span><i class="lamp amber"></i>22:41: excluded</span><span><i class="lamp"></i>States: airborne</span>' :
      '<span><i class="lamp green"></i>16 Nov cruise run: complete</span><span><i class="lamp"></i>Its numerical checks: resolved</span>' +
      '<span><i class="lamp green"></i>Terminal responses: 90 flights</span><span><i class="lamp green"></i>22:41 check: compared</span><span><i class="lamp"></i>Aircraft located: no</span>';
    let legacyCatalogue = isFlightLab && document.body.dataset.flightCatalogue === 'legacy';
    const strip = el('section', hasCatalogue ? 'ix-strip' : 'ix-strip ix-project-strip', hasCatalogue ?
      '<div><div class="ix-cap">Aircraft and flight</div><div class="ix-id">9M-MRO · B777-200ER<small>Malaysia Airlines MH370 · 7–8 March 2014 UTC</small></div></div>' +
      '<div><div class="ix-cap">Record status</div><div class="ix-lamps" id="ix-catalogue-status">' + catalogueStatus(legacyCatalogue) + '</div></div>' +
      '<div id="ix-catalogue-summary">' + catalogueSummary(legacyCatalogue) + '</div>' :
      '<div><div class="ix-cap">Research record</div><div class="ix-id">MH370 Model Atlas<small>Saved results, with the scope of each experiment stated</small></div></div>' +
      '<div class="ix-project-links"><a href="statements.html#t1">Current interpretation</a><a href="runs.html">Run status and model families</a><a href="evidence.html">Reports and result folders</a></div>');
    strip.setAttribute('aria-label', hasCatalogue ? 'Status of the catalogue shown, not of the whole project' : 'Research navigation');
    nav.after(strip);
    const main = el('div', 'ix-main'), rack = el('aside', 'ix-rack'), work = el('main', 'ix-work');
    work.id = 'main-content'; work.tabIndex = -1;
    rack.setAttribute('aria-label', 'Reference rack');
    const tree = el('ul', 'ix-tree');
    SECTIONS.forEach(s => { if (!s) { tree.append(el('li', 'sep')); return; } if (typeof s === 'string') { tree.append(el('li', 'grp', s)); return; }
      const li = el('li'), a = el('a'); a.href = s[0]; a.textContent = s[1]; if (s[0] === file) a.setAttribute('aria-current', 'page'); li.append(a); tree.append(li); });
    const b1 = el('div', 'ix-box', '<b>Sections</b>'); b1.append(tree);
    const catalogueEpochs = legacy => legacy ? '<b>Earlier saved epochs, UTC</b><div class="ix-ro">' +
      '<div><span>FIRST SAVED</span><output>19:41:03</output></div><div><span>POWERED SAVE</span><output>00:11:00</output></div>' +
      '<div><span>FINAL TRANSMISSION</span><output>00:19:37</output></div><div><span>EXCLUDED</span><output>22:41</output></div></div>' :
      '<b>Cruise study epochs, UTC</b><div class="ix-ro">' +
      '<div><span>STARTING STATE</span><output>19:41:03</output></div><div><span>LAST FITTED TIME</span><output>00:11:00</output></div>' +
      '<div><span>FUEL HORIZON</span><output>00:40:00</output></div><div><span>NOT FITTED</span><output>22:41</output></div></div>';
    const b2 = el('div', 'ix-box', isLrcPilot ?
      '<b>LRC pilot epochs, UTC</b><div class="ix-ro">' +
      '<div><span>STARTING STATE</span><output>19:41:03</output></div><div><span>LAST FITTED TIME</span><output>00:11:00</output></div>' +
      '<div><span>LRC FUEL EVENTS</span><output>00:13:07–00:17:28</output></div><div><span>NOT FITTED</span><output>22:41</output></div></div>' : isMachStudy ?
      '<b>TASK042 epochs, UTC</b><div class="ix-ro">' +
      '<div><span>ASSUMED START</span><output>19:41:03</output></div><div><span>POWERED STATE</span><output>00:11:00</output></div>' +
      '<div><span>FUEL WINDOW</span><output>00:16:29–00:17:59</output></div><div><span>22:41</span><output>BTO excluded; BFO fitted</output></div></div>' : isFlightLab ? catalogueEpochs(legacyCatalogue) :
      '<b>Reference epochs, UTC</b><div class="ix-ro">' +
      '<div><span>RADAR HANDOFF</span><output>18:22:12</output></div><div><span>FINAL LOG-ON</span><output>00:19:29</output></div>' +
      '<div><span>LAST TRANSMISSION</span><output>00:19:37</output></div><div><span>FUEL / FLOOR EVENTS</span><output>case-dependent</output></div></div>');
    if (isFlightLab) window.addEventListener('atlas:catalogue', event => {
      legacyCatalogue = event.detail && event.detail.catalogue === 'legacy';
      strip.querySelector('#ix-catalogue-summary').innerHTML = catalogueSummary(legacyCatalogue);
      strip.querySelector('#ix-catalogue-status').innerHTML = catalogueStatus(legacyCatalogue);
      b2.innerHTML = catalogueEpochs(legacyCatalogue);
    });
    const b3 = el('div', 'ix-box', '<b>How to read a label</b><div class="ix-key">' +
      '<span><i class="tag ok">OBS</i>measured or published</span><span><i class="tag frozen">FRZ</i>frozen model or method</span>' +
      '<span><i class="tag prov">PROV</i>provisional or under review</span><span><i class="tag blocked">NEG</i>tested scenario rejected</span><span><i class="tag prov">N/A</i>not available or uncomputed</span></div>');
    rack.append(b1, b2, b3);
    rest.forEach(n => work.append(n));
    main.append(rack, work); app.append(main);
    work.querySelectorAll('table').forEach(t => {
      let w = t.closest('.scroll,.ix-well');
      if (!w) { w = el('div', 'ix-well'); t.before(w); w.append(t); }
      if (!w.hasAttribute('tabindex')) w.tabIndex = 0;
      if (!w.hasAttribute('role')) w.setAttribute('role', 'region');
      if (!w.hasAttribute('aria-label') && !w.hasAttribute('aria-labelledby')) w.setAttribute('aria-label', ((t.caption && t.caption.textContent.trim()) || 'Data table') + '; scroll horizontally if needed');
    });
    const status = el('footer', 'ix-status', '<div>Document: ' + here + '</div><div class="flex">Model coordinates are conditional; observation and source layers are labelled separately. No aircraft location is established.</div><div class="mono" id="ix-clock"></div>');
    app.append(status);
    const tick = () => { const d = new Date(); status.querySelector('#ix-clock').textContent = 'now ' + d.toISOString().slice(11, 16) + ' UTC'; };
    tick(); setInterval(tick, 30000);
    window.dispatchEvent(new Event('resize'));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true }); else init();
})();



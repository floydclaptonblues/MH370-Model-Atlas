/* BFO error map: controls and drawing. The fits run in src/bfo_error_worker.js. */
{
const K=BFO_K,LAND=BFO_LAND,REACH=BFO_REACH,MIX=BFO_MIX,$=i=>document.getElementById('bm-'+i),M=makeModel(K);
const UTC=['19:41','20:41','21:41','22:41','00:11','00:19'],ARC=['2nd arc, 19:41','3rd arc, 20:41','4th arc, 21:41','5th arc, 22:41','6th arc, 00:11','7th arc, 00:19'];
const GROUPS=[['Satellite terminal on the aircraft',[
 ['off','Fixed offset after the 18:25 restart',-5,13,.5,'Hz','The terminal lost power and restarted in the air. DSTG found that this offset differs between flights and allowed 25 Hz. Beyond the limits here, the five hourly readings no longer fit. Above +7 Hz the aircraft must have left its radar track by 18:28.'],
 ['gate','Offset misread at the gate',-2,2,.5,'Hz','The starting offset comes from readings before departure, logged in whole hertz and varying by a few. 2 Hz was taken from that spread. The reading at 17:07, on a known track, agrees within 3 Hz.'],
 ['drift','Oscillator drift by 00:19',-6,6,.5,'Hz','The oscillator that sets the transmit frequency can wander slowly. Up to 1 Hz an hour was assumed. Nothing checks it after 18:28.',1],
 ['scale',"Terminal's own Doppler correction, wrong scale",-.6,.6,.1,'%','The terminal cancels most of the aircraft\'s Doppler shift before it transmits. The 17:07 reading, on a known track, allows an error of up to 0.6% in that correction.']]],
 ['Aircraft motion',[
 ['speed','Ground speed sent to the terminal',0,2,.25,'kt','An error in inertial ground speed swings back and forth about every 84 minutes. An ordinary size of 2 knots was assumed.',1],
 ['phase','Where that swing was at 18:25',0,84,4,'min','Not known, so any point in the swing is allowed. It does nothing while the speed error is zero.'],
 ['climb','Slow climb or descent left out',-100,100,10,'ft/min','The terminal does not correct for vertical speed. 100 ft/min was assumed.',1]]],
 ['Perth ground station',[
 ['perth',"Perth's reference record after 21:20",-7,7,.5,'Hz','The last tracked aircraft that night checks this record until 21:20, to within 7 Hz. A later error is possible but unlikely, because the published record runs smoothly to midnight.'],
 ['clock','Clock of that record',-5,5,.5,'min','A clock error shifts when the eclipse correction is applied. Nothing checks it directly, so 5 minutes was assumed. An hour is not supported by the computed eclipse times.',1]]]];
const ALL=GROUPS.flatMap(g=>g[1]),fmt=(v,u,s)=>(v>0&&s?'+':v<0?'−':'')+(+Math.abs(v).toFixed(2))+(u=='%'?'%':' '+u),deg=x=>Math.abs(x).toFixed(1)+(x<0?'°S':'°N');
$('ctl').innerHTML=GROUPS.map(([n,l])=>`<fieldset><legend>${n}</legend>${l.map(([i,t,a,b,s,u,w,as])=>`<div class="bm-c"><label for="bm-${i}"><span>${t}${as?' <span class="tag prov">assumed size</span>':''}</span><output id="bm-${i}-o" for="bm-${i}"></output></label><input type="range" id="bm-${i}" min="${a}" max="${b}" step="${s}" value="0"><div class="bm-lim"><span>${fmt(a,u,1)}</span><span>${fmt(b,u,1)}</span></div><p class="bm-why">${w}</p></div>`).join('')}</fieldset>`).join('');
const read=()=>{const s={};for(const c of ALL)s[c[0]]=+$(c[0]).value;s.sf=+document.querySelector('[name=bm-sf]:checked').value;return s};
let R=null,want=null,busy=false,timer=0,seqNo=0,name='no added error',flying=name,shown=name;
// ---- worker, with a plain fallback
let W=null,direct=null;
const fallback=()=>{W=null;direct??=makeFitter(K);busy=false;pump()};
try{W=new Worker('src/bfo_error_worker.js?v=20261229');W.postMessage(K);W.onmessage=e=>{busy=false;R=e.data[1];shown=flying;paint();pump()};W.onerror=fallback}catch(e){W=null}
function pump(){if(busy||!want)return;const j=want;want=null;busy=true;flying=j[3];if(W)W.postMessage(j);else{direct??=makeFitter(K);setTimeout(()=>{R=direct(j[1],j[2]);busy=false;shown=flying;paint();pump()},0)}}
function ask(){const s=read();for(const c of ALL)$(c[0]+'-o').textContent=fmt(s[c[0]],c[5],c[0]!='phase'&&c[0]!='speed');want=[++seqNo,s,false,name];pump();clearTimeout(timer);timer=setTimeout(()=>{want=[++seqNo,read(),true,name];pump()},220)}
$('section-map').addEventListener('input',e=>{if(e.target.type=='range'||e.target.name=='bm-sf'){name=ALL.every(c=>c[0]=='phase'||+$(c[0]).value==0)?'no added error':'this setting';ask()}else draw()});
const set=(v,n)=>{name=n;for(const c of ALL)$(c[0]).value=v[c[0]]??0;ask()};
$('p0').onclick=()=>set({},'no added error');$('p1').onclick=()=>set({off:7},'offset +7 Hz');$('p2').onclick=()=>set({off:5,drift:6},'offset +5, drift +6 Hz');
$('p3').onclick=()=>set({off:1.5,gate:2,drift:6,scale:.6,speed:2,phase:16,climb:-100,perth:7,clock:-4},'all pushed north');$('p4').onclick=()=>set({off:4,drift:-6,scale:-.6,speed:2,phase:8,climb:100,perth:-4.5,clock:5},'all pushed south');
const gauss=()=>Math.sqrt(-2*Math.log(1-Math.random()))*Math.cos(6.2832*Math.random());
$('p5').onclick=()=>{const v={};for(const[i,,a,b]of ALL)v[i]=i=='phase'?Math.random()*84:i=='speed'?Math.min(2,Math.abs(gauss())):Math.max(a,Math.min(b,gauss()*(i=='off'?2.5:b/2)));v.perth=0;set(v,'a random mix')};
// ---- map
const cv=$('map'),cx=cv.getContext('2d'),st=$('strip'),sx=st.getContext('2d'),D=Math.PI/180,mer=la=>Math.log(Math.tan(Math.PI/4+la*D/2))/D,inv=y=>(2*Math.atan(Math.exp(y*D))-Math.PI/2)/D;
let V={x:95,y:mer(-18),k:8},moved=false,scr=[];
const size=(c,x)=>{const d=window.devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;if(c.width!=Math.round(w*d)||c.height!=Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}x.setTransform(d,0,0,d,0,0);return[w,h]};
const fitTo=(a,b,c,d)=>{const w=cv.clientWidth,h=cv.clientHeight,y0=mer(c),y1=mer(d);V={x:(a+b)/2,y:(y0+y1)/2,k:Math.min(w/(b-a),h/(y1-y0))}};
const RINGS=[0,1,2,3,4,5].map(i=>{const r=[];for(let b=-180;b<=180;b+=2)r.push(M.ring(i,b,0));return r});
const str=(c,r)=>Math.exp(-Math.max(0,c-r)/2);
function draw(){const[w,h]=size(cv,cx);if(!w)return;const X=lo=>w/2+(lo-V.x)*V.k,Y=la=>h/2-(mer(la)-V.y)*V.k,line=p=>{cx.beginPath();p.forEach((q,i)=>i?cx.lineTo(X(q[1]),Y(q[0])):cx.moveTo(X(q[1]),Y(q[0])))};
 cx.fillStyle='#06263f';cx.fillRect(0,0,w,h);cx.lineCap='butt';cx.lineJoin='round';
 cx.strokeStyle='#17405f';cx.lineWidth=1;cx.fillStyle='#8fb0c8';cx.font='13px Tahoma,Verdana,sans-serif';const gs=V.k>14?5:10;
 for(let la=-60;la<=60;la+=gs){line([[la,-60],[la,200]]);cx.stroke()}for(let lo=-40;lo<=180;lo+=gs){line([[-80,lo],[80,lo]]);cx.stroke()}
 cx.fillStyle='#5b6b57';cx.strokeStyle='#8a9a83';cx.beginPath();for(const p of LAND){for(let i=0;i<p.length;i+=2){const a=X(p[i]/100),b=Y(p[i+1]/100);i?cx.lineTo(a,b):cx.moveTo(a,b)}cx.closePath()}cx.fill('evenodd');cx.stroke();
 const txt=(t,x,y,c,al)=>{cx.textAlign=al||'left';cx.lineWidth=3.5;cx.strokeStyle='#06263f';cx.strokeText(t,x,y);cx.fillStyle=c;cx.fillText(t,x,y)};
 for(let la=-60;la<=60;la+=gs){const y=Y(la);if(y>14&&y<h-20)txt(la?Math.abs(la)+(la<0?'°S':'°N'):'0°',4,y-3,'#b5cbdc')}
 for(let lo=-40;lo<=180;lo+=gs){const x=X(lo);if(x>44&&x<w-16)txt(Math.abs(lo)+(lo<0?'°W':'°E'),x,h-5,'#b5cbdc','center')}
 // thin lines: the timing rings themselves
 RINGS.forEach((r,i)=>{cx.strokeStyle=i==5?'rgba(255,216,58,.42)':'rgba(95,227,255,.34)';cx.lineWidth=1;line(r);cx.stroke()});
 scr=[];if(!R)return;
 const seg=(p,q)=>{const x0=X(p[1]),y0=Y(p[0]),x1=X(q[1]),y1=Y(q[0]),n=Math.hypot(x1-x0,y1-y0)||1,e=.35/n;cx.beginPath();cx.moveTo(x0-(x1-x0)*e,y0-(y1-y0)*e);cx.lineTo(x1+(x1-x0)*e,y1+(y1-y0)*e);cx.stroke()};
 // the most any mix allows: violet band beside each arc
 if($('showreach').checked){const E=REACH[String(R.s.sf)],r0=R.ref0;for(const k of[0,1,2,3,4,5]){const q=k==5?E[4].map(a=>[a[3],a[4],a[5]]):E[k].map(a=>[a[1],a[2],a[5]]);
  cx.lineWidth=k==5?14:9;let run=[];const flush=()=>{if(run.length>1){cx.strokeStyle='rgba(143,127,224,.62)';line(run);cx.stroke()}run=[]};
  for(let i=0;i<q.length;i++){const v=str(q[i][2],r0);if(v>.97)run.push(q[i]);if(i&&(v<=.97||str(q[i-1][2],r0)<=.97)){const s=(str(q[i-1][2],r0)+v)/2;if(v<=.97)flush();if(s>.02){cx.strokeStyle=`rgba(143,127,224,${(s*.62).toFixed(3)})`;seg(q[i-1],q[i])}}}flush()}}
 R.rings.forEach((o,k)=>{for(let i=1;i<o.lat.length;i++){const s=(str(o.chi[i-1],R.ref)+str(o.chi[i],R.ref))/2;if(s>.01){cx.strokeStyle=k==5?`rgba(255,216,58,${s.toFixed(3)})`:`rgba(95,227,255,${s.toFixed(3)})`;cx.lineWidth=(k==5?3:2)+s*(k==5?6:4);seg([o.lat[i-1],o.lon[i-1]],[o.lat[i],o.lon[i]])}}
  o.lat.forEach((la,i)=>scr.push([X(o.lon[i]),Y(la),k,i]))});
 const b=R.best,P=b.P.concat([b.p7]);
 if($('showpath').checked){cx.setLineDash([5,5]);cx.strokeStyle='#fff';cx.lineWidth=1.6;line(P);cx.stroke();cx.setLineDash([]);P.slice(0,5).forEach(p=>{cx.beginPath();cx.arc(X(p[1]),Y(p[0]),3.5,0,7);cx.fillStyle='#fff';cx.fill()})}
 const dot=(p,r,f,s)=>{cx.beginPath();cx.arc(X(p[1]),Y(p[0]),r,0,7);if(f){cx.fillStyle=f;cx.fill()}cx.strokeStyle=s;cx.lineWidth=2;cx.stroke()};
 const n0=Math.hypot(X(b.p7[1])-X(R.base.best[1]),Y(b.p7[0])-Y(R.base.best[0]))>16;
 if(n0){dot(R.base.best,6,null,'#fff');txt('No added error',X(R.base.best[1])+12,Y(R.base.best[0])+16,'#fff')}
 dot(b.p7,7,'#ff5a36','#fff');cx.font='700 15px Tahoma,Verdana,sans-serif';txt(deg(b.p7[0])+' at 00:19',X(b.p7[1])+13,Y(b.p7[0])+(n0?-6:5),'#fff');cx.font='13px Tahoma,Verdana,sans-serif';
 // each arc's time, beside the best path's place on it
 P.slice(0,5).forEach((p,k)=>txt(UTC[k],X(p[1])-9,Y(p[0])+(k==4?-4:4),'#9eeeff','right'));
 for(const[n,la,lo,al]of[['Kuala Lumpur',3.14,101.69,1],['Perth',-31.95,115.86,-1],['Near last radar, 18:28',7.1,95.6,1]]){cx.fillStyle='#fff';cx.fillRect(X(lo)-2.5,Y(la)-2.5,5,5);let ty=Y(la)-6;const ly=Y(b.p7[0])+(n0?-6:5),lx=X(b.p7[1])+13;
  // keep a place name clear of the crossing's own label
  if(al<0&&lx<X(lo)&&lx+125>X(lo)-45&&Math.abs(ly-ty)<17)ty=ly<=Y(la)+2?Y(la)+17:Y(la)-14;
  if(V.k>4.2)txt(n,X(lo)+al*8,ty,'#fff',al<0?'right':'left')}
 strip()}
// ---- fit along the 7th arc by latitude
let SX=null;function strip(){const[w,h]=size(st,sx);if(!w||!R)return;const a=-45,b=-8,l=10,r=10,X=q=>l+(q-a)/(b-a)*(w-l-r),B=h-22,mixH=h>130?26:18,T=20,Y=s=>B-mixH-s*(B-mixH-T);SX=x=>a+(x-l)/(w-l-r)*(b-a);
 sx.fillStyle='#06263f';sx.fillRect(0,0,w,h);sx.font='13px Tahoma,Verdana,sans-serif';sx.textAlign='center';
 for(let q=-45;q<=-10;q+=5){sx.strokeStyle='#17405f';sx.lineWidth=1;sx.beginPath();sx.moveTo(X(q),T);sx.lineTo(X(q),B);sx.stroke();sx.fillStyle='#b5cbdc';if(w>480||q%10==0)sx.fillText(-q+'°S',Math.max(20,X(q)),h-6)}
 const area=(q,f,s,dash,lw)=>{const p=q.filter(v=>v[0]>a&&v[0]<b).sort((m,n)=>m[0]-n[0]);if(!p.length)return;sx.beginPath();p.forEach((v,i)=>i?sx.lineTo(X(v[0]),Y(v[1])):sx.moveTo(X(v[0]),Y(v[1])));if(s){sx.setLineDash(dash||[]);sx.strokeStyle=s;sx.lineWidth=lw||2;sx.stroke();sx.setLineDash([])}if(f){sx.lineTo(X(p.at(-1)[0]),Y(0));sx.lineTo(X(p[0][0]),Y(0));sx.closePath();sx.fillStyle=f;sx.fill()}};
 const S=R.rings[5];area(REACH[String(R.s.sf)][4].map(v=>[v[3],str(v[5],R.ref0)]),'rgba(143,127,224,.45)','#8f7fe0');
 area(S.lat.map((q,i)=>[q,str(S.chi[i],R.ref)]),'rgba(255,216,58,.55)','#ffd83a');
 area(R.base.lat.map((q,i)=>[q,str(R.base.chi[i],R.ref0)]),null,'#fff',[5,4],1.6);
 const H={};let m=0;for(const q of MIX){const c=Math.floor(q);H[c]=(H[c]||0)+1;m=Math.max(m,H[c])}for(const c in H){const y=H[c]/m*(mixH-5);sx.fillStyle='#aab4bd';sx.fillRect(X(+c)+1,B-y,X(+c+1)-X(+c)-2,y)}
 sx.textAlign='left';sx.fillStyle='#fff';sx.fillText(w>620?'Fit along the 7th arc by latitude. Dashed: no added error. North is to the right.':'Fit along the 7th arc. Dashed: no error.',l,14)}
function paint(){draw();const b=R.best,l=x=>x.toFixed(1),range=q=>l(Math.abs(q[1]))+' to '+l(Math.abs(q[0]))+'°S',d=b.chi-R.ref0,c=R.s.sf==4.3?'':' at '+R.s.sf+' Hz scatter';
 $('nm').textContent='Best 7th-arc crossing, '+shown;$('where').textContent=deg(b.p7[0])+', '+l(b.p7[1])+'°E';
 $('rng').textContent=`One sigma: ${range(R.s1)}. 90%: ${range(R.s2)}.`;
 const none=shown=='no added error'&&ALL.every(c=>c[0]=='phase'||R.s[c[0]]==0);
 $('say').textContent=none?`Misfit ${l(b.chi)}${c}. This is the starting case.`:`Misfit ${l(b.chi)}, against ${l(R.ref0)} with no added error. `+(d<=1?'The satellite data cannot tell this setting from no error, so it is possible.':d<=2.71?'It fits a little worse. Still possible.':d<=9?'It fits poorly, so the arcs almost vanish.':'It fits nowhere, so the arcs fade out.');
 $('spd').textContent=`Needs about ${Math.round(b.v)} knots over the ground. Fuel not checked. Best place north of 18°N: misfit ${Math.round(R.north.chi)}.`;
 const h=$('hz').tBodies[0];h.replaceChildren();b.pr.forEach((p,i)=>{const r=h.insertRow();const sg=v=>(v>=.05?'+':v<=-.05?'−':'')+Math.abs(v).toFixed(1);[UTC[i],K.BFO[i],sg(p-b.f0[i]),p.toFixed(1),sg(K.BFO[i]-p)].forEach(v=>{r.insertCell().textContent=v})})}
// ---- pointer
const tell=(x,y)=>{let m=null,d=26;for(const q of scr){const e=Math.hypot(q[0]-x,q[1]-y);if(e<d){d=e;m=q}}if(!m)return false;const o=R.rings[m[2]],i=m[3],s=str(o.chi[i],R.ref);$('tip').textContent=`${ARC[m[2]]}, ${deg(o.lat[i])} ${o.lon[i].toFixed(1)}°E: brightness ${Math.round(s*100)}%, misfit ${o.chi[i]<100?o.chi[i].toFixed(1):Math.round(o.chi[i])}, needs about ${Math.round(o.v[i])} knots over the ground.`;return true};
const pts=new Map();let pin=0;const at=e=>{const r=e.currentTarget.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
const zoom=(f,x,y)=>{const w=cv.clientWidth,h=cv.clientHeight;x??=w/2;y??=h/2;const k=Math.max(2,Math.min(80,V.k*f));V.x+=(x-w/2)*(1/V.k-1/k);V.y-=(y-h/2)*(1/V.k-1/k);V.k=k;moved=true;draw()};
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);pts.set(e.pointerId,at(e));tell(...at(e))});
cv.addEventListener('pointermove',e=>{const p=at(e),o=pts.get(e.pointerId);if(!o){tell(...p);return}pts.set(e.pointerId,p);if(pts.size==1){V.x-=(p[0]-o[0])/V.k;V.y+=(p[1]-o[1])/V.k;if(p[0]!=o[0]||p[1]!=o[1])moved=true;draw()}else{const[a,b]=[...pts.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pin)zoom(d/pin,(a[0]+b[0])/2,(a[1]+b[1])/2);pin=d}});
for(const n of['pointerup','pointercancel'])cv.addEventListener(n,e=>{pts.delete(e.pointerId);pin=0});
cv.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0015),...at(e))},{passive:false});
st.addEventListener('pointermove',e=>{if(!R||!SX)return;const q=SX(at(e)[0]),o=R.rings[5];let i=0;o.lat.forEach((v,j)=>{if(Math.abs(v-q)<Math.abs(o.lat[i]-q))i=j});if(Math.abs(o.lat[i]-q)<1)$('tip').textContent=`7th arc, ${deg(o.lat[i])} ${o.lon[i].toFixed(1)}°E: brightness ${Math.round(str(o.chi[i],R.ref)*100)}%, misfit ${o.chi[i].toFixed(1)}, needs about ${Math.round(o.v[i])} knots over the ground.`});
const south=()=>{fitTo(76,118,-45,13);moved=false;draw()};$('zs').onclick=south;$('zw').onclick=()=>{fitTo(16,122,-51,53);moved=true;draw()};$('zi').onclick=()=>zoom(1.4);$('zo').onclick=()=>zoom(1/1.4);
$('copy').onclick=()=>{if(!R)return;const s=R.s,L=['# '+ALL.map(c=>c[0]+'='+s[c[0]]).join(' ')+' scatter_Hz='+s.sf,'arc_utc,latitude_deg,longitude_deg,misfit,brightness,mean_ground_speed_kt'];R.rings.forEach((o,k)=>o.lat.forEach((v,i)=>L.push([UTC[k],v.toFixed(3),o.lon[i].toFixed(3),o.chi[i].toFixed(2),str(o.chi[i],R.ref).toFixed(4),Math.round(o.v[i])].join(','))));navigator.clipboard.writeText(L.join('\n')).then(()=>$('tip').textContent='Copied this fit as CSV.',()=>$('tip').textContent='The browser refused the copy.')};
const ro=new ResizeObserver(()=>{if(moved)draw();else south()});ro.observe(cv);ro.observe(st);south();ask();
}

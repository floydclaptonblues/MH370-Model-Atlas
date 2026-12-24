(function(){
'use strict';
const G=window.MH370_GRID;if(!G)return;const M=G.meta,C=G.cells,$=id=>document.getElementById(id);
const EX=Object.keys(M.experiments),PRI=M.pri,T=M.txt;
const COL={A:'#1a7f37',O:'#b26a00',I:'#6a3d9a',N:'#b03030',U:'#8a8a8a',a:'#1565c0',p:'#1565c0',n:'#7d8fa6',S:'#333'};
const CLIMB={U:'Unchanged level or no climb',C:'Climb to a higher level, or starting at a set time',CC:'Continuous cruise climb',NR:'Not recorded'};
const st={exp:new Set(EX),mark:new Set(PRI),climb:new Set(Object.keys(CLIMB)),fuel:new Set(Object.keys(M.fuel)),q:new Set(Object.keys(M.q2241)),sel:-1,az:-32,el:22,t:'t0011'};
function glyph(g,m,x,y,s,hot){g.lineWidth=hot?2.6:1.4;g.strokeStyle=hot?'#000':COL[m];g.fillStyle=COL[m];
 if(m==='A'){g.beginPath();g.arc(x,y,s,0,7);g.fill();if(hot)g.stroke()}
 else if(m==='O'){g.beginPath();g.moveTo(x,y-s*1.15);g.lineTo(x+s*1.1,y+s*.85);g.lineTo(x-s*1.1,y+s*.85);g.closePath();g.fill();if(hot)g.stroke()}
 else if(m==='I'){g.beginPath();g.moveTo(x,y-s*1.2);g.lineTo(x+s*1.2,y);g.lineTo(x,y+s*1.2);g.lineTo(x-s*1.2,y);g.closePath();g.fillStyle='#fff';g.fill();g.strokeStyle=hot?'#000':COL[m];g.lineWidth=2.2;g.stroke()}
 else if(m==='N'){g.strokeStyle=hot?'#000':COL[m];g.lineWidth=hot?3:2.2;g.beginPath();g.moveTo(x-s*.85,y-s*.85);g.lineTo(x+s*.85,y+s*.85);g.moveTo(x+s*.85,y-s*.85);g.lineTo(x-s*.85,y+s*.85);g.stroke()}
 else if(m==='a'||m==='p'||m==='n'){const r=m==='n'?s*.8:s*1.1;g.beginPath();g.moveTo(x,y-r);g.lineTo(x+r,y);g.lineTo(x,y+r);g.lineTo(x-r,y);g.closePath();g.fillStyle=m==='p'?'#fff':COL[m];g.fill();g.strokeStyle=hot?'#000':COL[m];g.lineWidth=m==='p'?2:1;g.stroke()}
 else if(m==='S'){g.strokeStyle=hot?'#000':COL[m];g.lineWidth=1.6;g.beginPath();g.moveTo(x-s*.7,y);g.lineTo(x+s*.7,y);g.moveTo(x,y-s*.7);g.lineTo(x,y+s*.7);g.stroke()}
 else{g.fillStyle='#fff';g.strokeStyle=hot?'#000':COL[m];g.lineWidth=1.2;g.beginPath();g.rect(x-s*.6,y-s*.6,s*1.2,s*1.2);g.fill();g.stroke()}}
const any=(s,set)=>{for(const ch of s)if(set.has(ch))return true;return false};
function inCfg(c,k){return st.exp.has(c.e)&&st.mark.has(k[2])&&st.climb.has(k[4])&&any(k[5],st.fuel)&&any(k[6],st.q)}
function cellMark(c){let best=null,n=0;if(!st.exp.has(c.e))return[null,0];
 if(c.cfg){for(const k of c.cfg)if(inCfg(c,k)){n++;if(best===null||PRI.indexOf(k[2])<PRI.indexOf(best))best=k[2]}}
 else for(const key in c.k){const p=key.split('|');if(st.mark.has(p[0])&&st.climb.has(p[1])&&st.fuel.has(p[2])&&st.q.has(p[3])){n+=c.k[key];if(best===null||PRI.indexOf(p[0])<PRI.indexOf(best))best=p[0]}}
 return[best,n]}
/* ---- controls ---- */
function mini(m){const cv=document.createElement('canvas');cv.width=32;cv.height=32;cv.className='fg-g';glyph(cv.getContext('2d'),m,16,16,m==='U'?9:10,false);return cv}
function boxes(host,items,set){host.innerHTML='';items.forEach(([k,label,g])=>{const l=document.createElement('label'),i=document.createElement('input');i.type='checkbox';i.checked=set.has(k);i.onchange=()=>{i.checked?set.add(k):set.delete(k);redraw()};l.append(i);if(g)l.append(mini(g));const s=document.createElement('span');s.textContent=label;l.append(s);host.append(l)})}
boxes($('fg-exp'),EX.map(e=>[e,M.experiments[e].name+' ('+Object.values(M.counts[e]).reduce((a,b)=>a+b,0).toLocaleString('en')+')']),st.exp);
boxes($('fg-mark'),[...PRI].map(m=>[m,M.marks[m]+' ('+EX.reduce((a,e)=>a+(M.counts[e][m]||0),0).toLocaleString('en')+')',m]),st.mark);
{const l=document.createElement('p');l.className='sub';l.style.margin='4px 0 0';l.textContent='Circles, triangles and crosses are flight-engine results. Diamonds are fast-model results. A plus sign is a starting state with no outcome.';$('fg-mark').append(l)}
boxes($('fg-climb'),Object.entries(CLIMB).map(([k,v])=>[k,v]),st.climb);
boxes($('fg-fuel'),Object.entries(M.fuel).map(([k,v])=>[k,v]),st.fuel);
boxes($('fg-q'),Object.entries(M.q2241).map(([k,v])=>[k,v]),st.q);
/* ---- 3D ---- */
const c3=$('fg3'),g3=c3.getContext('2d');let hit=[];const vw={z:1,x:0,y:0,move:false};
const X=m=>(m-0.58)/0.29*12,Y=ft=>ft==null?-1.3:(ft-24000)/11000*5,LA0=Math.floor(M.latRange[0]),LA1=Math.ceil(M.latRange[1]),ZL=5.2,LZ0=ZL+1.0,LZS=0.3,NL=M.lanes.length,NL1=M.lanes.filter(l=>l[0]==='LRC').length;
const LZ=n=>LZ0+n*LZS+(n>=NL1?0.7:0);const Z=c=>c.la!=null?(LA1-c.la)/(LA1-LA0)*ZL:LZ(c.ln);
const ZMAX=LZ0+NL*LZS+1.2;
function proj(){const a=st.az*Math.PI/180,e=st.el*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a),se=Math.sin(e),ce=Math.cos(e),w=c3.width,h=c3.height,S=49*vw.z*Math.min(w/1100,h/760),cx=w*0.48+vw.x*w,cy=h*0.47+vw.y*h;
 return(x,y,z)=>{const dx=x-6,dz=z-ZMAX/2,xr=dx*ca-dz*sa,zr=dx*sa+dz*ca;return[cx+S*xr,cy-S*(zr*se+(y-1.6)*ce),zr]}}
function line(P,a,b,col,lw,dash){g3.setLineDash(dash||[]);g3.strokeStyle=col;g3.lineWidth=lw||1;g3.beginPath();const p=P(...a),q=P(...b);g3.moveTo(p[0],p[1]);g3.lineTo(q[0],q[1]);g3.stroke();g3.setLineDash([])}
function text(P,s,pt,col,al,dy){const p=P(...pt);g3.fillStyle=col||'#222';g3.textAlign=al||'center';g3.fillText(s,p[0],p[1]+(dy||0))}
function draw3(){const P=proj(),w=c3.width,h=c3.height;g3.fillStyle='#fff';g3.fillRect(0,0,w,h);g3.font='16px Tahoma,Arial,sans-serif';g3.textBaseline='middle';
 const y0=-1.3;
 for(let m=0.60;m<=0.861;m+=0.05){line(P,[X(m),y0,0],[X(m),y0,ZMAX],'#dcdcdc',1);text(P,m.toFixed(2),[X(m),y0,0],'#222','center',16)}
 text(P,'Commanded Mach',[6,y0,0],'#000080','center',36);
 line(P,[0,y0,0],[12,y0,0],'#666',1.4);line(P,[0,y0,0],[0,y0,ZMAX],'#666',1.4);line(P,[0,y0,ZL],[12,y0,ZL],'#bbb',1);line(P,[0,y0,LZ0-0.2],[12,y0,LZ0-0.2],'#bbb',1,[5,4]);
 const flat0=Math.abs(P(12,y0,0)[1]-P(12,y0,ZMAX)[1])+Math.abs(P(12,y0,0)[0]-P(12,y0,ZMAX)[0])<60;if(!flat0)for(let la=LA0;la<=LA1;la++){const z=(LA1-la)/(LA1-LA0)*ZL;line(P,[0,y0,z],[12,y0,z],'#e4e4e4',1);text(P,(la?Math.abs(la)+'°'+(la<0?'S':'N'):'0°'),[12.15,y0,z],'#222','left',0)}
 if(Math.abs(P(12,y0,0)[1]-P(12,y0,ZMAX)[1])+Math.abs(P(12,y0,0)[0]-P(12,y0,ZMAX)[0])>=60)text(P,'Latitude at 19:41',[13.3,y0,ZL/2],'#000080','left',0);
 const blocks=[[0,NL1-1,'LRC pilot'],[NL1,NL-1,'Mach 0.80–0.84 trials']];
 if(Math.abs(P(12,y0,0)[1]-P(12,y0,ZMAX)[1])+Math.abs(P(12,y0,0)[0]-P(12,y0,ZMAX)[0])>=60)text(P,'(19:41 position not saved)',[12.25,y0,LZ(NL-1)+0.75],'#000080','left',0);const flat=Math.abs(P(12,y0,0)[1]-P(12,y0,ZMAX)[1])+Math.abs(P(12,y0,0)[0]-P(12,y0,ZMAX)[0])<60;if(flat){text(P,'(turn the view to see the 19:41 position axis)',[12,y0,0],'#000080','right',36)}
 for(const b of blocks){if(flat)break;const z0=LZ(b[0]),z1=LZ(b[1]);line(P,[12,y0,z0],[12,y0,z1],'#000080',3);text(P,b[2],[12.25,y0,(z0+z1)/2],'#000080','left',0)}
 line(P,[0,y0,0],[0,Y(35000),0],'#666',1.4);
 for(const ft of[26000,28000,30000,32000,34000]){line(P,[0,Y(ft),0],[0.15,Y(ft),0],'#666',1.4);text(P,(ft/1000)+',000 ft',[0,Y(ft),0],'#222','right',0)}
 text(P,'level not saved',[0,y0,0],'#222','right',-12);text(P,'Level at 19:41',[0,Y(35000),0],'#000080','right',-16);
 const items=[];C.forEach((c,i)=>{const[m,n]=cellMark(c);if(m===null)return;const p=P(X(c.m),Y(c.y),Z(c));items.push([p[2],p[0],p[1],m,i,n])});
 items.sort((a,b)=>b[0]-a[0]);hit=items;let cfgs=0;
 for(const it of items){cfgs+=it[5];const hot=it[4]===st.sel;if((it[3]!=='U'&&it[3]!=='S'&&C[it[4]].e!=='BLANKET')||hot){const c=C[it[4]],f=P(X(c.m),y0,Z(c));g3.strokeStyle=hot?'#000':'rgba(0,0,0,.07)';g3.lineWidth=hot?1.4:1;g3.beginPath();g3.moveTo(it[1],it[2]);g3.lineTo(f[0],f[1]);g3.stroke()}}
 for(const it of items)glyph(g3,it[3],it[1],it[2],it[3]==='U'?3:(it[3]==='S'?4:(C[it[4]].e==='BLANKET'?4.2:6)),it[4]===st.sel);
 const s=items.find(it=>it[4]===st.sel);if(s){g3.strokeStyle='#000';g3.lineWidth=2;g3.beginPath();g3.arc(s[1],s[2],12,0,7);g3.stroke()}
 $('fg-count').textContent='Showing '+cfgs.toLocaleString('en')+' of '+M.rows.toLocaleString('en')+' rows, in '+items.length.toLocaleString('en')+' of '+M.cells.toLocaleString('en')+' cells. One mark is one cell: one experiment, arrival or group, speed and level. A cell holding several rows is shown when any of its rows matches the filters, with the highest-ranked matching outcome; the full list opens when it is selected. Fast-model starts are grouped in half-degree bins of 19:41 latitude.'}
let raf=0,moved=false,g0=null;const ptr=new Map();
const later=()=>{if(!raf)raf=requestAnimationFrame(()=>{raf=0;draw3()})};
const cpos=e=>{const b=c3.getBoundingClientRect();return[(e.clientX-b.left)/b.width,(e.clientY-b.top)/b.height]};
function zoomAt(f,fx,fy){const z=Math.max(0.5,Math.min(12,vw.z*f)),k=z/vw.z;if(k===1)return;const ox=0.48+vw.x,oy=0.47+vw.y;vw.x=fx-(fx-ox)*k-0.48;vw.y=fy-(fy-oy)*k-0.47;vw.z=z;later()}
function gesture(){const p=[...ptr.values()];if(p.length===1)g0={n:1,x:p[0][0],y:p[0][1],az:st.az,el:st.el,vx:vw.x,vy:vw.y,pan:p[0][2]};else if(p.length>=2){const b=c3.getBoundingClientRect();g0={n:2,d:Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1])||1,mx:((p[0][0]+p[1][0])/2-b.left)/b.width,my:((p[0][1]+p[1][1])/2-b.top)/b.height}}else g0=null}
c3.addEventListener('pointerdown',e=>{if(ptr.size===0)moved=false;ptr.set(e.pointerId,[e.clientX,e.clientY,vw.move||e.shiftKey||e.button===1||e.button===2]);if(ptr.size>1)moved=true;gesture();c3.setPointerCapture(e.pointerId)});
c3.addEventListener('pointermove',e=>{const q=ptr.get(e.pointerId);if(!q||!g0)return;q[0]=e.clientX;q[1]=e.clientY;const p=[...ptr.values()],b=c3.getBoundingClientRect();
 if(g0.n===1&&p.length===1){const dx=e.clientX-g0.x,dy=e.clientY-g0.y;if(Math.abs(dx)+Math.abs(dy)>5)moved=true;if(!moved)return;if(g0.pan){vw.x=g0.vx+dx/b.width;vw.y=g0.vy+dy/b.height}else{st.az=g0.az-dx*.4;st.el=Math.max(0,Math.min(89,g0.el+dy*.3))}later()}
 else if(g0.n===2&&p.length>=2){const d=Math.hypot(p[0][0]-p[1][0],p[0][1]-p[1][1])||1,mx=((p[0][0]+p[1][0])/2-b.left)/b.width,my=((p[0][1]+p[1][1])/2-b.top)/b.height;vw.x+=mx-g0.mx;vw.y+=my-g0.my;zoomAt(d/g0.d,mx,my);g0.d=d;g0.mx=mx;g0.my=my;later()}});
function pick(e){const b=c3.getBoundingClientRect(),x=(e.clientX-b.left)/b.width*c3.width,y=(e.clientY-b.top)/b.height*c3.height;let best=-1,bd=(18*c3.width/1100)**2;for(const it of hit){const d=(it[1]-x)**2+(it[2]-y)**2;if(d<bd||(d===bd&&it[3]!=='U')){bd=d;best=it[4]}}
 if(best>=0){st.sel=best;detail();redraw()}}
c3.addEventListener('pointerup',e=>{const had=ptr.delete(e.pointerId);if(had&&ptr.size===0&&!moved)pick(e);gesture()});
c3.addEventListener('pointercancel',e=>{ptr.delete(e.pointerId);gesture()});
c3.addEventListener('contextmenu',e=>e.preventDefault());
c3.addEventListener('wheel',e=>{if(!(e.ctrlKey||e.metaKey||isFull()))return;e.preventDefault();const[fx,fy]=cpos(e);zoomAt(Math.exp(-e.deltaY*(e.ctrlKey?0.01:0.0015)),fx,fy)},{passive:false});
c3.addEventListener('dblclick',e=>{const[fx,fy]=cpos(e);zoomAt(1.6,fx,fy)});
c3.addEventListener('keydown',e=>{const k=e.key;if(k==='+'||k==='=')zoomAt(1.25,.5,.5);else if(k==='-')zoomAt(0.8,.5,.5);else if(k==='0'){vw.z=1;vw.x=vw.y=0;later()}else if(k==='ArrowLeft'){vw.x+=.05;later()}else if(k==='ArrowRight'){vw.x-=.05;later()}else if(k==='ArrowUp'){vw.y+=.05;later()}else if(k==='ArrowDown'){vw.y-=.05;later()}else return;e.preventDefault()});
/* full screen: the grid, its filters and the selected record together */
const wrap=document.querySelector('.fg-wrap'),fsb=$('fg-full');
const dcard=$('fg-detail-card'),dhome=[dcard.parentNode,dcard.nextSibling];
const isFull=()=>document.fullscreenElement===wrap||wrap.classList.contains('fg-max');
function fit(){if(isFull())wrap.querySelector('.fg-right').appendChild(dcard);else if(dcard.parentNode!==dhome[0])dhome[0].insertBefore(dcard,dhome[1]);if(isFull()){const box=c3.parentElement.getBoundingClientRect(),hh=Math.max(240,window.innerHeight-box.top-(wrap.querySelector('.fg-left').getBoundingClientRect().bottom-box.bottom)-8),k=Math.min(2,Math.max(1.2,window.devicePixelRatio||1.4));c3.style.height=hh+'px';c3.width=Math.round(box.width*k);c3.height=Math.round(hh*k)}else{c3.style.height='';c3.width=1100;c3.height=760}fsb.textContent=isFull()?'Exit full screen':'Full screen';fsb.setAttribute('aria-pressed',isFull());draw3()}
fsb.onclick=()=>{if(isFull()){if(document.fullscreenElement)document.exitFullscreen();else{wrap.classList.remove('fg-max');document.body.style.overflow='';fit()}}else if(wrap.requestFullscreen)wrap.requestFullscreen().catch(()=>{wrap.classList.add('fg-max');document.body.style.overflow='hidden';fit()});else{wrap.classList.add('fg-max');document.body.style.overflow='hidden';fit()}};
document.addEventListener('fullscreenchange',()=>setTimeout(fit,60));window.addEventListener('resize',()=>{if(isFull())fit()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&wrap.classList.contains('fg-max')){wrap.classList.remove('fg-max');document.body.style.overflow='';fit()}});
$('fg-zin').onclick=()=>zoomAt(1.4,.5,.5);$('fg-zout').onclick=()=>zoomAt(1/1.4,.5,.5);$('fg-zreset').onclick=()=>{vw.z=1;vw.x=vw.y=0;st.az=-32;st.el=22;draw3()};
const mvb=$('fg-move');mvb.onclick=()=>{vw.move=!vw.move;mvb.setAttribute('aria-pressed',vw.move);mvb.textContent=vw.move?'Drag moves':'Drag turns';c3.style.cursor=vw.move?'grab':'crosshair'};
$('fg-v1').onclick=()=>{st.az=0;st.el=0;draw3()};$('fg-v2').onclick=()=>{st.az=0;st.el=89;draw3()};$('fg-v3').onclick=()=>{st.az=-32;st.el=22;draw3()};
/* ---- detail ---- */
const esc=s=>String(s).replace(/[&<>"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]));
function detail(){const c=C[st.sel];if(!c)return;const E=M.experiments[c.e],rows=c.cfg?c.cfg.length:Object.values(c.k).reduce((a,b)=>a+b,0);
 const lvl=c.y==null?'not saved in the trial table':c.y.toLocaleString('en')+' ft ('+esc(c.yk)+')';
 const pos=c.la==null?'not saved in the public table':c.lo==null?esc(c.g):Math.abs(c.la).toFixed(3)+'°'+(c.la<0?'S':'N')+', '+c.lo.toFixed(3)+'°E';const short=s=>s.split(/ \(|,| or /)[0];
 let h='<p><b>'+esc(E.name)+'</b> · '+esc(E.date)+' · '+esc(E.engine)+'</p><div class="note"><b>Rule of this experiment.</b> '+esc(E.rule)+'</div>'+
 '<div class="scroll" style="margin-top:8px"><table><tr><th>Arrival or group</th><th>Commanded Mach</th><th>Level at 19:41</th><th>Position at 19:41</th><th>Rows in this cell</th></tr><tr><td>'+esc(c.g)+'</td><td>'+c.m.toFixed(3)+'</td><td>'+lvl+'</td><td>'+pos+'</td><td>'+rows.toLocaleString('en')+'</td></tr></table></div>'+
 (c.cfg?'<div class="scroll" style="max-height:300px;margin-top:8px"><table><tr><th>Record</th><th>Climb policy</th><th>Outcome in that experiment\'s own words</th><th>Fuel</th><th>22:41 timing</th></tr>'+c.cfg.map(k=>'<tr><td><code>'+esc(k[0])+'</code></td><td>'+esc(T[k[1]])+'</td><td>'+esc(T[k[3]])+'</td><td>'+[...k[5]].map(x=>esc(short(M.fuel[x]))).join('; ')+'</td><td>'+[...k[6]].map(x=>esc(short(M.q2241[x]))).join('; ')+'</td></tr>').join('')+'</table></div>'
  :'<p style="margin-top:8px">'+Object.entries(c.st).map(([s,n])=>n.toLocaleString('en')+' × '+esc(s)).join(' · ')+'. Incoming levels: '+c.inc.map(v=>v.toLocaleString('en')+' ft').join(', ')+'. The individual solutions are rows of the published table linked below.</p>')+
 '<p style="margin-top:8px"><a href="'+E.article+'">Original result</a> · <a href="'+E.method+'">Method</a> · <a href="'+E.source+'">Source table</a></p>';
 $('fg-detail').innerHTML=h}
/* ---- map ---- */
const cm=$('fgm'),gm=cm.getContext('2d'),B=[-41,-25,86,102];
function arc(r){const out=[],[cl,co,th]=r,c0=cl*Math.PI/180,c1=co*Math.PI/180;for(let la=B[0];la<=B[1];la+=0.25){let best=null,bd=9;for(let lo=B[2];lo<=B[3];lo+=0.02){const a=la*Math.PI/180,b=lo*Math.PI/180,ang=Math.acos(Math.sin(a)*Math.sin(c0)+Math.cos(a)*Math.cos(c0)*Math.cos(b-c1))*180/Math.PI,d=Math.abs(ang-th);if(d<bd){bd=d;best=lo}}if(bd<0.03)out.push([la,best])}return out}
const ARCS=[['6th arc (00:11)',arc(M.rings['00:11'])],['7th arc (00:19)',arc(M.rings['00:19'])]];
function drawMap(){const w=cm.width,h=cm.height,mx=la=>0,XX=lo=>50+(lo-B[2])/(B[3]-B[2])*(w-70),YY=la=>14+(B[1]-la)/(B[1]-B[0])*(h-50);
 gm.fillStyle='#eef3f8';gm.fillRect(0,0,w,h);gm.font='15px Tahoma,Arial,sans-serif';gm.textBaseline='middle';
 for(let la=-40;la<=-25;la+=5){gm.strokeStyle='#cdd6df';gm.lineWidth=1;gm.beginPath();gm.moveTo(XX(B[2]),YY(la));gm.lineTo(XX(B[3]),YY(la));gm.stroke();gm.fillStyle='#222';gm.textAlign='right';gm.fillText(-la+'°S',44,YY(la))}
 for(let lo=85;lo<=105;lo+=5){gm.strokeStyle='#cdd6df';gm.beginPath();gm.moveTo(XX(lo),YY(B[0]));gm.lineTo(XX(lo),YY(B[1]));gm.stroke();gm.fillStyle='#222';gm.textAlign='center';gm.fillText(lo+'°E',XX(lo),h-16)}
 ARCS.forEach(([nm,p],k)=>{gm.strokeStyle='#000080';gm.lineWidth=k?2:1.2;gm.setLineDash(k?[]:[6,5]);gm.beginPath();p.forEach((q,i)=>i?gm.lineTo(XX(q[1]),YY(q[0])):gm.moveTo(XX(q[1]),YY(q[0])));gm.stroke();gm.setLineDash([])});
 gm.fillStyle='#000080';gm.textAlign='left';gm.fillText('solid: 7th arc (00:19) · dashed: 6th arc (00:11)',56,26);
 const PCV=M.pc.map(s=>{const p=s.split('|');return st.mark.has(p[0])&&st.climb.has(p[1])&&st.fuel.has(p[2])&&st.q.has(p[3])}),okp=p=>st.exp.has(C[p[2]].e)&&PCV[p[3]],P=G.pts[st.t];let n=0,ns=0,out=0;
 gm.fillStyle='rgba(60,90,130,.45)';for(const p of P){if(!okp(p)||p[2]===st.sel)continue;if(p[0]<B[0]||p[0]>B[1]||p[1]<B[2]||p[1]>B[3]){out++;continue}n++;gm.fillRect(XX(p[1])-1.5,YY(p[0])-1.5,3,3)}
 for(const p of P){if(p[2]!==st.sel||!okp(p))continue;if(p[0]<B[0]||p[0]>B[1]||p[1]<B[2]||p[1]>B[3]){out++;continue}ns++;gm.fillStyle='#d11';gm.strokeStyle='#000';gm.lineWidth=1;gm.beginPath();gm.arc(XX(p[1]),YY(p[0]),5,0,7);gm.fill();gm.stroke()}
 const which={t0011:'at 00:11 UTC: saved by the cruise catalogue, the 74-arrival continuation, the earlier catalogue and the fast-model blanket solve.',tfuel:'at a recorded fuel-exhaustion event: saved by the cruise catalogue, the 74-arrival continuation, the LRC pilot and the fast-model blanket solve. Only flights with a recorded event time are shown.',thorizon:'at the end of the modelled cruise, about 30 minutes after 00:11 UTC, with engine fuel remaining: fast-model blanket solve only. These are not fuel-exhaustion positions; where they stop is set by the length of the calculation, not by the aircraft.',t001937:'at 00:19:37 UTC: end-of-flight responses of the cruise catalogue, the 74-arrival continuation, the earlier catalogue\'s campaign, the northern closing run, and the second-group test of 130 catalogue and LRC flights. Every response that reached 00:19:37 is drawn, compatible with the final transmissions or not. Flights that share one response map have it drawn once, on the representative flight; one flight can carry responses from more than one test.'}[st.t];
 $('fg-mapnote').textContent=(n+ns).toLocaleString('en')+' saved model positions '+which+(st.sel>=0?' Selected cell: '+ns+' (red).':'')+(out?' '+out+' lie outside this map frame.':'')+' The map applies the filters to each saved flight separately, so a grid cell that holds flights of more than one class shows only the matching ones here. Experiments without a saved position at this time are absent, not excluded. These are conditional airborne model states, not crash locations.'}
document.querySelectorAll('input[name=fgt]').forEach(r=>r.onchange=()=>{st.t=r.value;drawMap()});
function redraw(){draw3();drawMap()}
/* ---- coverage table ---- */
$('fg-cov').innerHTML='<tr><th>Experiment</th><th>Model</th><th class=n>Rows</th>'+[...PRI].map(m=>'<th class=n>'+esc(M.marks[m].replace('Flight engine: ','').replace('Fast model: ','Fast model, '))+'</th>').join('')+'<th>Level axis</th><th>19:41 position</th></tr>'+EX.map(e=>{const v=M.counts[e],c=C.find(x=>x.e===e),t=Object.values(v).reduce((a,b)=>a+b,0);return'<tr><td><a href="'+M.experiments[e].article+'">'+esc(M.experiments[e].name)+'</a></td><td>'+esc(M.experiments[e].engine)+'</td><td class=n>'+t.toLocaleString('en')+'</td>'+[...PRI].map(m=>'<td class=n>'+(v[m]||0).toLocaleString('en')+'</td>').join('')+'<td>'+esc(c.yk)+'</td><td>'+(c.la!=null?'saved':'not saved in the public table')+'</td></tr>'}).join('');
window.MH370_GRID_VIEW={select:i=>{if(C[i]){st.sel=i;detail();redraw()}}};
redraw();
})();

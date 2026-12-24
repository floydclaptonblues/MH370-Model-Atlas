/* Searched zones map on the Canonical data page. Published survey coverage only; no model output. */
(function(){'use strict';
const Z=window.MH370_ZONES,cv=document.getElementById('sz-map');if(!Z||!cv)return;
const ctx=cv.getContext('2d'),out=document.getElementById('sz-read'),K=Math.cos(33*Math.PI/180);
const L=[
 {id:'dt',name:'Deep-tow sonar, 2014–2017 search',short:'Deep tow',col:'#28469a',what:'Sonar data present (Fugro vessels, towed side-scan sonar). Documented coverage.'},
 {id:'gp',name:'Go Phoenix survey extent',short:'Go Phoenix',col:'#1f7a3d',what:'Outline of the survey extent only. Where data exists inside it is not resolved here.'},
 {id:'dhj',name:'Dong Hai Jiu 101 survey extent',short:'Dong Hai Jiu 101',col:'#b85c00',what:'Outline of the survey extent only. Where data exists inside it is not resolved here.'},
 {id:'oi',name:'Ocean Infinity 2018, from a written description',short:'2018 (described)',col:'#7a2a8a',what:'A band 22 nautical miles either side of the arc from 25°S to 36°S, drawn from a published description. No survey map is held; not verified.'},
 {id:'t18',name:'Ocean Infinity 2018, public tracker’s outline',short:'2018 (tracker)',col:'#c0182a',what:'Outline drawn by the MH370-CAPTION.net tracker. An analyst’s drawing, not a survey record. Its south-west end is open where it meets the earlier search.'},
 {id:'t25',name:'Ocean Infinity proposed area (2024), public tracker’s outline',short:'Proposed 2024 (tracker)',col:'#00695c',what:'Two outlines the tracker labels as the area Ocean Infinity proposed in 2024. A proposal as drawn by an analyst; it does not show what was covered in 2025–26.'}];
const VIEWS={all:[84,104.5,-41,-24],south:[84.5,97,-40.5,-32],north:[90,104,-36.5,-24.5]};
let view=VIEWS.all.slice(),hi=null,pick=null,img=new Image(),mask=null,drag=null;
const on={dt:true,gp:true,dhj:true,oi:true,t18:true,t25:true};
img.onload=()=>{const c=document.createElement('canvas');c.width=img.width;c.height=img.height;const x=c.getContext('2d');x.drawImage(img,0,0);try{mask=x.getImageData(0,0,c.width,c.height)}catch(e){mask=null}draw()};img.src=Z.mask.src+'?v=20261223';
function size(){const w=cv.clientWidth,dpr=window.devicePixelRatio||1,asp=((view[3]-view[2]))/((view[1]-view[0])*K);const h=Math.round(w*asp);cv.style.height=h+'px';cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);return[w,h]}
let WH=[0,0];const X=l=>(l-view[0])/(view[1]-view[0])*WH[0],Y=l=>(view[3]-l)/(view[3]-view[2])*WH[1];
const LON=x=>view[0]+x/WH[0]*(view[1]-view[0]),LAT=y=>view[3]-y/WH[1]*(view[3]-view[2]);
function path(r){ctx.beginPath();r.forEach((p,i)=>i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1])));ctx.closePath()}
const alpha=id=>!on[id]?0:(hi&&hi!==id?0.18:1);
function draw(){WH=size();const[w,h]=WH;ctx.fillStyle='#eef3f7';ctx.fillRect(0,0,w,h);
 ctx.font='11px Tahoma,Verdana,Arial,sans-serif';ctx.lineWidth=1;ctx.textBaseline='alphabetic';
 for(let la=Math.ceil(view[2]/2)*2;la<=view[3];la+=2){ctx.strokeStyle='#cfd8df';ctx.beginPath();ctx.moveTo(0,Y(la));ctx.lineTo(w,Y(la));ctx.stroke();ctx.fillStyle='#444';ctx.fillText(Math.abs(la)+'°S',4,Y(la)-3)}
 for(let lo=Math.ceil(view[0]/2)*2;lo<=view[1];lo+=2){ctx.strokeStyle='#cfd8df';ctx.beginPath();ctx.moveTo(X(lo),0);ctx.lineTo(X(lo),h);ctx.stroke();ctx.fillStyle='#444';ctx.fillText(lo+'°E',X(lo)+3,h-4)}
 if(alpha('oi')){ctx.globalAlpha=alpha('oi');path(Z.band2018);ctx.fillStyle='rgba(122,42,138,0.13)';ctx.fill();ctx.setLineDash([6,4]);ctx.strokeStyle=L[3].col;ctx.lineWidth=1.5;ctx.stroke();ctx.setLineDash([]);ctx.globalAlpha=1}
 if(alpha('dt')&&img.complete&&img.naturalWidth){ctx.globalAlpha=alpha('dt');ctx.imageSmoothingEnabled=true;ctx.drawImage(img,X(Z.mask.w),Y(Z.mask.n),X(Z.mask.e)-X(Z.mask.w),Y(Z.mask.s)-Y(Z.mask.n));ctx.globalAlpha=1}
 [['gp',Z.gp,L[1].col,[2,3]],['dhj',Z.dhj,L[2].col,[8,3]]].forEach(([id,rs,col,dash])=>{if(!alpha(id))return;ctx.globalAlpha=alpha(id);ctx.strokeStyle=col;ctx.lineWidth=2;ctx.setLineDash(dash);rs.forEach(r=>{path(r);ctx.stroke()});ctx.setLineDash([]);ctx.globalAlpha=1});
 const open=r=>{ctx.beginPath();r.forEach((p,i)=>i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1])))};
 [['t18',[Z.t18],L[4].col],['t25',Z.t25,L[5].col]].forEach(([id,rs,col])=>{if(!alpha(id))return;ctx.globalAlpha=alpha(id);ctx.strokeStyle=col;ctx.lineWidth=2;rs.forEach(r=>{open(r);ctx.stroke()});ctx.globalAlpha=1});
 ctx.strokeStyle='#000';ctx.lineWidth=1.5;ctx.beginPath();Z.arc.forEach((p,i)=>i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1])));ctx.stroke();
 const lab=(t,lo,la,col)=>{const x=X(lo),y=Y(la);if(x<0||x>w-40||y<10||y>h-4)return;ctx.font='bold 11.5px Tahoma,Verdana,Arial,sans-serif';const tw=ctx.measureText(t).width;ctx.fillStyle='rgba(255,255,255,.85)';ctx.fillRect(x-3,y-11,tw+6,15);ctx.fillStyle=col;ctx.fillText(t,x,y)};
 lab('7th arc (40,000 ft)',99.6,-27.3,'#000');if(alpha('oi')===1)lab('2018, from a description',97.2,-30.9,L[3].col);if(alpha('t18')===1)lab('2018, tracker’s outline',100.3,-27.9,L[4].col);if(alpha('t25')===1)lab('Proposed 2024, tracker’s outline',94.6,-35.3,L[5].col);if(alpha('dt')===1)lab('Deep-tow sonar data',86.2,-36.6,L[0].col);if(alpha('gp')===1)lab('Go Phoenix extent',95.95,-33.6,L[1].col);if(alpha('dhj')===1)lab('Dong Hai Jiu 101 extent',89.2,-34.6,L[2].col);
 if(pick){const x=X(pick[0]),y=Y(pick[1]);ctx.strokeStyle='#c00';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x-7,y);ctx.lineTo(x+7,y);ctx.moveTo(x,y-7);ctx.lineTo(x,y+7);ctx.stroke()}}
function inPoly(r,x,y){let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const a=r[i],b=r[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])c=!c}return c}
function inMask(lo,la){if(!mask)return null;const m=Z.mask,px=Math.floor((lo-m.w)/m.res),py=Math.floor((m.n-la)/m.res);if(px<0||py<0||px>=mask.width||py>=mask.height)return false;return mask.data[(py*mask.width+px)*4+3]>0}
function read(lo,la){pick=[lo,la];const dt=inMask(lo,la),r=[['Deep-tow sonar data',dt===null?'not available':dt?'yes':'no'],['Go Phoenix extent',Z.gp.some(p=>inPoly(p,lo,la))?'inside':'outside'],['Dong Hai Jiu 101 extent',Z.dhj.some(p=>inPoly(p,lo,la))?'inside':'outside'],['2018, band from a description',inPoly(Z.band2018,lo,la)?'inside':'outside'],['2018, tracker’s outline',inPoly(Z.t18,lo,la)?'inside':'outside'],['Proposed 2024, tracker’s outline',Z.t25.some(p=>inPoly(p,lo,la))?'inside':'outside']];
 out.innerHTML='<b>'+Math.abs(la).toFixed(2)+'°S, '+lo.toFixed(2)+'°E</b> &nbsp; '+r.map(x=>x[0]+': <b>'+x[1]+'</b>').join(' &middot; ')+'<br><span class="sub">The deep-tow layer is read on a 0.005° grid (about 0.5 km). Inside coverage means sonar data exists there, not that wreckage would have been detected. The tracker’s outlines are open lines, closed with a straight line for this readout; its 2018 outline also encloses part of the earlier search. What was covered in 2025–26 is not on this map.</span>';draw()}
const pos=e=>{const b=cv.getBoundingClientRect();return[e.clientX-b.left,e.clientY-b.top]};
cv.addEventListener('pointerdown',e=>{drag={p:pos(e),v:view.slice(),moved:false};cv.setPointerCapture(e.pointerId)});
cv.addEventListener('pointermove',e=>{if(!drag)return;const p=pos(e),dx=p[0]-drag.p[0],dy=p[1]-drag.p[1];if(Math.abs(dx)+Math.abs(dy)>4)drag.moved=true;if(!drag.moved)return;const sx=(drag.v[1]-drag.v[0])/WH[0],sy=(drag.v[3]-drag.v[2])/WH[1];view=[drag.v[0]-dx*sx,drag.v[1]-dx*sx,drag.v[2]+dy*sy,drag.v[3]+dy*sy];draw()});
cv.addEventListener('pointerup',e=>{if(drag&&!drag.moved){const p=pos(e);read(LON(p[0]),LAT(p[1]))}drag=null});
function zoom(f){const cx=(view[0]+view[1])/2,cy=(view[2]+view[3])/2,hw=(view[1]-view[0])/2*f,hh=(view[3]-view[2])/2*f;if(hw<0.4||hw>25)return;view=[cx-hw,cx+hw,cy-hh,cy+hh];draw()}
cv.addEventListener('keydown',e=>{const s=(view[1]-view[0])*0.1,t=(view[3]-view[2])*0.1,k=e.key;if(k==='ArrowLeft')view=[view[0]-s,view[1]-s,view[2],view[3]];else if(k==='ArrowRight')view=[view[0]+s,view[1]+s,view[2],view[3]];else if(k==='ArrowUp')view=[view[0],view[1],view[2]+t,view[3]+t];else if(k==='ArrowDown')view=[view[0],view[1],view[2]-t,view[3]-t];else if(k==='+'||k==='=')return zoom(0.7);else if(k==='-')return zoom(1/0.7);else return;e.preventDefault();draw()});
document.getElementById('sz-in').onclick=()=>zoom(0.7);document.getElementById('sz-out').onclick=()=>zoom(1/0.7);
document.querySelectorAll('[data-sz-view]').forEach(b=>b.onclick=()=>{view=VIEWS[b.dataset.szView].slice();draw()});
const leg=document.getElementById('sz-legend');
L.forEach(l=>{const row=document.createElement('div');row.className='sz-row';row.innerHTML='<label><input type="checkbox" checked> <span class="sz-sw" style="--c:'+l.col+'" data-k="'+l.id+'"></span><b>'+l.name+'</b></label> <button type="button" aria-pressed="false">Highlight</button><div class="sub">'+l.what+'</div>';
 row.querySelector('input').onchange=e=>{on[l.id]=e.target.checked;draw()};const b=row.querySelector('button');b.onclick=()=>{hi=hi===l.id?null:l.id;leg.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed','false'));if(hi){b.setAttribute('aria-pressed','true');on[l.id]=true;row.querySelector('input').checked=true}draw()};leg.appendChild(row)});
window.addEventListener('resize',draw);draw();
})();

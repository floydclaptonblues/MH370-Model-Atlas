'use strict';
const fs=require('fs'), assert=require('assert'), M=require('./model_bundle.js');
const {DEFAULTS:D,RETAINED:R,settled,integrate,crystalPpb}=M;
const T=(h,m,s=0)=>h*3600+m*60+s,tOn1=T(18,24,30),tOn2=T(24,19,30);
const marks=[T(19,41,3),T(20,41,5),T(21,41,27),T(22,41,22),T(24,11,0)],CH=30;
const names=['T_end','tau_h','p_hPa','onset_utc','early_off_min','late_off_min','slow','case_K_W','electronics_W','conv_exp'];
const levels=[[-30,-20,-10,0],[0.5,1,2,4],[200,250,300],[T(17,21),T(17,30),T(18,0),T(18,15)],[20,49,78],[1,2,3],['full','off','scaled'],[0.25,0.5,1.0],[20,40,60],[0.3,0.5,0.8]];
const central=[-30,1,250,T(17,30),49,2,'full',0.5,40,0.5];
const akey=x=>[...x.slice(0,5),...x.slice(7)].join('|');
function scenarios(){
 const out=new Map();
 for(const te of [-30,-20])for(const tau of levels[1])for(const pr of levels[2])for(const early of levels[4])for(const heat of levels[7])for(const elec of levels[8])for(const exp of levels[9]){
  const x=[te,tau,pr,T(17,30),early,2,'full',heat,elec,exp];out.set(akey(x),{x,wide:true,extras:[]});
 }
 for(let j=0;j<levels.length;j++)for(const v of levels[j]){
  const x=central.slice();x[j]=v;const k=akey(x);if(!out.has(k))out.set(k,{x,wide:false,extras:[]});
  const o=out.get(k);if(!o.wide&&!o.extras.some(y=>y[0]===x[5]&&y[1]===x[6]))o.extras.push([x[5],x[6]]);
 }
 return [...out.values()];
}
const thermalCols=['oven_sag_max_K','sag_before_late_K','drift_1941_to_0011_hz','request_s','at_request_vs_0011_hz','at_ack_vs_0011_hz'];
function run(q,x,lates){
 const [Te,tau,pr,t0,early,_,__,heat,elec,exp]=x;
 const p={...D,...q,case_to_air_k_per_w:heat,electronics_dissipation_w:elec,convection_pressure_exponent:exp};
 const Cx=p.crystal_heat_capacity_j_per_k,Co=p.oven_heat_capacity_j_per_k;
 const tauX=Cx/(1/p.crystal_to_oven_k_per_w+1/p.crystal_to_case_k_per_w),tauO=Co/(1/p.oven_to_case_k_per_w+1/p.crystal_to_oven_k_per_w+p.ctrl_kp_w_per_k);
 const hOn=Math.min(1,0.4*Math.min(tauX,tauO)),hOff=Math.min(20,0.4*tauX);
 const st=settled(25,1013.25,p);
 const status=st.Ph<0?'baseline_requires_cooling':!st.ok?'baseline_heater_limit':'ok';
 if(!st.ok)return lates.map(l=>[l,[null,null,null,-1,null,null],status,st.Ph]);
 const tOff1=tOn1-early*60;
 let t=Math.min(t0,tOff1), s={s:st.s.slice(),integ:st.Ph},minTo=1e9;
 const air=tt=>tt<t0?25:Te+(25-Te)*Math.exp(-(tt-t0)/(tau*3600));
 const press=tt=>tt<t0?1013.25:pr;
 function step(dt,on,ta,pp,h){p.step_s=h; s=integrate(s,dt,on,ta,pp,p);}
 function adv(to,on,h){while(t<to-1e-9){const d=Math.min(CH,to-t,t<t0?t0-t:Infinity);step(d,on,air(t+d/2),press(t+d/2),h);t+=d;if(on&&t>tOn1+600)minTo=Math.min(minTo,s.s[0]);}}
 const amp=(slow,d)=>slow==='off'?0:slow==='scaled'?p.slow_mode_ppb*(1-Math.exp(-d/p.slow_mode_tau_s)):p.slow_mode_ppb;
 const hz=(tx,age,a)=>(crystalPpb(tx,p)+(a?a*Math.exp(-age/p.slow_mode_tau_s):0))*1e-9*p.carrier_hz;
 adv(tOff1,true,hOn);adv(tOn1,false,hOff);s.integ=0;
 const temperatures=marks.map(tm=>{adv(tm,true,hOn);return s.s[1]});
 const checkpoint={t,s,minTo}, out=[];
 for(const l of new Set(lates.map(r=>r[0]))){
  t=checkpoint.t;s=checkpoint.s;minTo=checkpoint.minTo;
  const tOff2=tOn2-l*60;adv(tOff2,true,hOn);const sag=p.oven_setpoint_c-minTo,sagPre=p.oven_setpoint_c-s.s[0];
  adv(tOn2,false,hOff);s.integ=0;
  let req=-1, txReq,txAck;
  for(let i=0;i<=1200;i++){
   if(req<0&&i>=p.boot_s&&s.s[0]>=p.oven_setpoint_c-p.oven_ready_band_c){req=i;txReq=s.s[1];}
   if(req>=0&&i>=req+8){txAck=s.s[1];break;}
   step(1,true,air(t),press(t),hOn);t++;
  }
  for(const [late,slow] of lates)if(late===l){
   const a=amp(slow,early*60), al=amp(slow,late*60), x0=hz(temperatures[0],marks[0]-tOn1,a), x1=hz(temperatures[4],marks[4]-tOn1,a);
   out.push([[l,slow],[sag,sagPre,x1-x0,req,req>=0?hz(txReq,req,al)-x1:null,txAck===undefined?null:hz(txAck,req+8,al)-x1],status,st.Ph]);
  }
 }
 return out;
}
function qFor(row){return Object.fromEntries(R.keys.map((k,i)=>[k,row[i+1]]));}
function replay(){
 const cases=[[-30,1,250],[-20,1,250],[-10,1,250],[-30,.5,250],[-30,2,250],[-30,1,200]];
 const lines=[fs.readFileSync('original/night_results.csv','utf8').split('\n')[0]];
 R.rows.forEach((row,i)=>{if(i%5)return; for(const v of cases)for(const [l,r] of run(qFor(row),[...v,T(17,30),49,2,'full',.5,40,.5],[[2,'full'],[2,'off']])){
 const rr=r[0]===null?['','','','','','']:r.map((a,j)=>a===null?'':j<3?a.toFixed(2):j===3?a:a.toFixed(1));
 lines.push([row[0],i,...v,l[1],...rr].join(','));
 }});
 assert.equal(lines.join('\n'),fs.readFileSync('original/night_results.csv','utf8'));
 console.error('Shared-prefix grid harness reproduced all 1,224 CSV rows byte-for-byte.');
}
function main(){
 const a=process.argv.slice(2);
 if(a[0]==='replay')return replay();
 const count=a[0]==='count';
 const c=scenarios(), ix=+a[0], N=+a[1], q0=Date.now();
 const all=[1,2,3].flatMap(l=>['full','off','scaled'].map(m=>[l,m]));
 const expect=c.reduce((n,x)=>n+(x.wide?9:x.extras.length),0)*R.rows.length;
 if(count){console.log({rows:expect,thermalConfigs:c.length,fullRows:levels.reduce((a,b)=>a*b.length,510),wide:c.filter(x=>x.wide).length});return;}
 const fmt=t=>[Math.floor(t/3600),Math.floor(t/60)%60].map(x=>String(x).padStart(2,'0')).join(':');
 function* lines(){
 yield ['island','row','curvature_a3',...names,'design',...thermalCols,'baseline_status','baseline_heater_W'].join(',')+'\n';
 for(let i=ix;i<R.rows.length;i+=N){
   const row=R.rows[i], q=qFor(row);
   for(const o of c)for(const [l,v,status,ph] of run(q,o.x,o.wide?all:o.extras)){
    const x=o.x.slice();x[3]=fmt(x[3]);x[5]=l[0];x[6]=l[1];
    yield [row[0],i,q.crystal_a3_ppb_per_k3,...x,o.wide?'cold_factorial':'oat',...v,status,ph].join(',')+'\n';
   }
   console.error(JSON.stringify({row:i,sec:(Date.now()-q0)/1000}));
 }
 }
 require('stream').Readable.from(lines(),{objectMode:false}).pipe(process.stdout);
}
if(require.main===module)main();

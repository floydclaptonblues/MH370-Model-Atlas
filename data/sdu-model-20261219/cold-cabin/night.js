const M=require('./model_bundle.js');const {DEFAULTS:D,RETAINED:R,settled,integrate,crystalPpb}=M;const fs=require('fs');
const H=s=>s; const T=(h,m,s=0)=>h*3600+m*60+s; const DAY=86400;
const t0=T(17,30),tOff1=T(18,24,30)-49*60,tOn1=T(18,24,30),tOff2=T(24,17,30),tOn2=tOff2+120;
const marks={'19:41':T(19,41,3),'20:41':T(20,41,5),'21:41':T(21,41,27),'22:41':T(22,41,22),'00:11':T(24,11,0)};
function step(state,dt,on,Ta,pr,p,hmax){const sv=p.step_s;p.step_s=hmax;const r=integrate(state,dt,on,Ta,pr,p);p.step_s=sv;return r;}
function run(q,Tend,tau,pr,slow){
  const p={...D,...q};if(slow==='off')p.slow_mode_ppb=0;
  const Cx=p.crystal_heat_capacity_j_per_k,Co=p.oven_heat_capacity_j_per_k;
  const tauX=Cx/(1/p.crystal_to_oven_k_per_w+1/p.crystal_to_case_k_per_w),tauO=Co/(1/p.oven_to_case_k_per_w+1/p.crystal_to_oven_k_per_w+p.ctrl_kp_w_per_k);
  const hOn=Math.min(1,0.4*Math.min(tauX,tauO)),hOff=Math.min(20,0.4*tauX);
  const st=settled(25,1013.25,p);if(!st.ok)return null;let s={s:st.s.slice(),integ:st.Ph};
  const Ta=t=>Tend+(25-Tend)*Math.exp(-(t-t0)/(tau*3600));
  const hz=(sx,since)=>(crystalPpb(sx[1],p)+(p.slow_mode_ppb?p.slow_mode_ppb*Math.exp(-since/p.slow_mode_tau_s):0))*1e-9*p.carrier_hz;
  let t=t0,minTo=1e9,f={};const CH=30;
  const adv=(to,on,h)=>{while(t<to-1e-9){const d=Math.min(CH,to-t);s=step(s,d,on,Ta(t+d/2),pr,p,h);t+=d;if(on&&t>tOn1+600)minTo=Math.min(minTo,s.s[0]);}};
  adv(tOff1,true,hOn);adv(tOn1,false,hOff);s.integ=0;
  for(const [k,tm] of Object.entries(marks)){adv(tm,true,hOn);f[k]=hz(s.s,t-tOn1);}
  adv(tOff2,true,hOn);const sagPre=p.oven_setpoint_c-s.s[0];adv(tOn2,false,hOff);s.integ=0;
  let req=-1,i=0,arr=[];
  while(i<=1200){if(req<0&&i>=p.boot_s&&s.s[0]>=p.oven_setpoint_c-p.oven_ready_band_c)req=i;arr.push(hz(s.s,i));if(req>=0&&i>=req+8)break;s=step(s,1,true,Ta(t),pr,p,hOn);t+=1;i++;}
  return {sag:p.oven_setpoint_c-minTo,sagPre,drift:f['00:11']-f['19:41'],f,req,atReq:req>=0?arr[req]-f['00:11']:NaN,atAck:req>=0?arr[req+8]-f['00:11']:NaN};
}
const cases=[[-30,1,250],[-20,1,250],[-10,1,250],[-30,0.5,250],[-30,2,250],[-30,1,200]];
const out=[['island','row','T_end','tau_h','p_hPa','slow','oven_sag_max_K','sag_before_0017_K','drift_1941_to_0011_hz','request_s','at_request_vs_0011_hz','at_ack_vs_0011_hz']];
R.rows.forEach((row,ri)=>{if(ri%5)return;const q={};R.keys.forEach((k,i)=>q[k]=row[i+1]);
 for(const [Te,tau,pr] of cases)for(const slow of ['full','off']){const r=run(q,Te,tau,pr,slow);
  if(!r){out.push([row[0],ri,Te,tau,pr,slow,'','','','','','']);continue;}
  out.push([row[0],ri,Te,tau,pr,slow,r.sag.toFixed(2),r.sagPre.toFixed(2),r.drift.toFixed(2),r.req,isNaN(r.atReq)?'':r.atReq.toFixed(1),isNaN(r.atAck)?'':r.atAck.toFixed(1)]);}});
fs.writeFileSync('night_results.csv',out.map(r=>r.join(',')).join('\n'));console.log('rows',out.length-1);

// Test: cases rejected by the guard, started instead from the real powered equilibrium (heater at zero, oven above set point),
// found by integrating 48 h powered at 25 C, 1013.25 hPa. Everything else as nightCase.
const fs=require('fs');const {nightCase}=require(__dirname+'/night_core.js');
const s=fs.readFileSync(__dirname+'/../model/brute.html','utf8');const g=id=>{const m=s.match(new RegExp('<script[^>]*id="'+id+'"[^>]*>'));const a=m.index+m[0].length;return s.slice(a,s.indexOf('</script>',a));};
const E0=new Function(g('s_mod')+'\n'+g('s_set')+'\nreturn {DEFAULTS,RETAINED,settled,integrate,crystalPpb};')();
const E={...E0, settled:(Ta,pr,p)=>{const st=E0.settled(Ta,pr,p);if(st.ok||st.Ph>=0)return st;
  // heater-off start: begin at set point, integrate 48 h powered; heater clamps at 0
  let x={s:st.s.slice(),integ:0};const sv=p.step_s;p.step_s=1;x=E0.integrate(x,48*3600,true,Ta,pr,p);p.step_s=sv;
  return {s:x.s,Ph:x.integ,ok:true,hot:true};}};
const R=E.RETAINED;let n=0,hot=0,ok=0,hit=0,lo=Infinity,best=null;
const T=(h,m)=>h*3600+m*60;
for(const Tend of [-30,-20])for(const pr of [200,250])for(const caseK of [0.5,1.0])for(const elec of [40,60])for(const conv of [0.5,0.8])
for(let ri=0;ri<R.rows.length;ri+=5){const row=R.rows[ri],q={};R.keys.forEach((k,i)=>q[k]=row[i+1]);
 const p={...E.DEFAULTS,...q,case_to_air_k_per_w:caseK,electronics_dissipation_w:elec,convection_pressure_exponent:conv};
 const st=E0.settled(25,1013.25,p); if(st.Ph>=0)continue; hot++;
 const x=nightCase(E,q,{Tend,tau:1,pr,onset:T(17,30),early:49,late:2,slow:'full',caseK,elec,conv});n++;
 if(isNaN(x.atAck))continue; if(Math.abs(x.drift)<=10){ok++;if(x.atAck<=-180)hit++;if(x.atAck<lo){lo=x.atAck;best={island:row[0],ri,Tend,pr,caseK,elec,conv,drift:x.drift,req:x.req,sagPre:x.sagPre};}}}
console.log({hotStarts:hot,withSample_driftOK:ok,atOrBelow180:hit,lowest:lo,best});

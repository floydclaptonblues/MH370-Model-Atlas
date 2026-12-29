/* BFO error map: smoothest ground path through the timing arcs, judged against the five hourly frequency readings.
   Constants are the published values in data/bfo-error-map-20261229/map-data.js. Nothing is fitted to a location. */
// Smoothest ground path that meets every timing ring, judged against the five hourly BFO values.
// Port of the 28 December Python method (paths.py, core.py). Earth-fixed frame, WGS84, metres, seconds, hertz.
function makeModel(K){
 const c=299792458,FU=1646.6525e6,A=6378137,E2=6.69437999014e-3,D=Math.PI/180,H=10668,KT=.514444;
 const PERTH=[-2368800,4881100,-3342000],NOM=[A+422000+35788120-0,0,0];
 const {sin,cos,atan2,asin,acos,sqrt,min,max,PI}=Math;
 const ecef=(la,lo,h)=>{const s=sin(la*D),k=cos(la*D),N=A/sqrt(1-E2*s*s);return[(N+h)*k*cos(lo*D),(N+h)*k*sin(lo*D),(N*(1-E2)+h)*s]};
 const S0=ecef(0,64.5,422000+35788120);
 const dest=(la,lo,b,d)=>{const p=la*D,B=b*D,q=asin(sin(p)*cos(d)+cos(p)*sin(d)*cos(B)),m=lo*D+atan2(sin(B)*sin(d)*cos(p),cos(d)-sin(p)*sin(q));return[q/D,m/D]};
 // ---- timing rings: place at a bearing from the point under the satellite, where the predicted timing equals the logged one
 const ring=(i,b,db)=>{const X=K.SX[i],R=(K.BT[i]+db+495679)*1e-6*c/2-Math.hypot(X[0]-PERTH[0],X[1]-PERTH[1],X[2]-PERTH[2]);let lo=.2,hi=1.3,q;
  for(let k=0;k<45;k++){const m=(lo+hi)/2;q=dest(K.sub[i][0],K.sub[i][1],b,m);const g=ecef(q[0],q[1],H);if(Math.hypot(X[0]-g[0],X[1]-g[1],X[2]-g[2])<R)lo=m;else hi=m}return q};
 const G0=-5,GN=191,spl=y=>{const n=y.length,u=new Float64Array(n),m=new Float64Array(n);for(let i=1;i<n-1;i++){const p=.5*m[i-1]+2;m[i]=-.5/p;u[i]=(3*(y[i+1]-2*y[i]+y[i-1])-.5*u[i-1])/p}
  for(let i=n-2;i>=0;i--)m[i]=m[i]*m[i+1]+u[i];return[Float64Array.from(y),m]};
 const ev=(s,b)=>{const x=b-G0,i=max(0,min(GN-2,Math.floor(x))),t=x-i,a=1-t,[y,m]=s;return a*y[i]+t*y[i+1]+((a*a*a-a)*m[i]+(t*t*t-t)*m[i+1])/6};
 const RG=[];for(let i=0;i<6;i++){const p=[],q=[];for(let k=0;k<GN;k++){p.push(ring(i,G0+k,0));q.push(ring(i,G0+k,20))}
  RG.push([spl(p.map(v=>v[0])),spl(p.map(v=>v[1])),spl(q.map((v,k)=>(v[0]-p[k][0])/20)),spl(q.map((v,k)=>(v[1]-p[k][1])/20))])}
 const pos=(i,b,db)=>[ev(RG[i][0],b)+ev(RG[i][2],b)*db,ev(RG[i][1],b)+ev(RG[i][3],b)*db];
 // ---- one leg: ground speed, first and last track
 const leg=(p,q,dt,o)=>{const a=p[0]*D,b=p[1]*D,e=q[0]*D,dl=q[1]*D-b,sa=sin(a),ca=cos(a),se=sin(e),ce=cos(e),cd=cos(dl),sd=sin(dl);
  const s=acos(min(1,sa*se+ca*ce*cd)),t0=atan2(sd*ce,ca*se-sa*ce*cd),t1=atan2(sd*ca,-ce*sa+se*ca*cd),m=(a+e)/2,ct=cos((t0+t1)/2)**2,w=1-E2*sin(m)**2,Mr=A*(1-E2)/w**1.5,Nr=A/sqrt(w),R=1/(ct/Mr+(1-ct)/Nr)+H;
  o[0]=s*R/dt;o[1]=t0;o[2]=t1;return o};
 const wrap=x=>{let y=(x+PI)%(2*PI);if(y<0)y+=2*PI;return y-PI};
 // ---- frequency: aircraft-satellite Doppler, the terminal's own correction, satellite-Perth Doppler, ground table
 const freq=(i,la,lo,v,tr,scale)=>{const X=K.SX[i],W=K.SV[i],g=ecef(la,lo,H),sl=sin(la*D),cl=cos(la*D),so=sin(lo*D),co=cos(lo*D),ve=v*sin(tr),vn=v*cos(tr),
  V=[-ve*so-vn*sl*co,ve*co-vn*sl*so,vn*cl];let d=[X[0]-g[0],X[1]-g[1],X[2]-g[2]],n=Math.hypot(...d);const up=FU*((V[0]-W[0])*d[0]+(V[1]-W[1])*d[1]+(V[2]-W[2])*d[2])/n/c;
  const f=ecef(la,lo,0);d=[S0[0]-f[0],S0[1]-f[1],S0[2]-f[2]];n=Math.hypot(...d);const comp=-scale*FU*(V[0]*d[0]+V[1]*d[1]+V[2]*d[2])/n/c;return up+comp+K.DN[i]+K.TAB[i]};
 const L=[[0,0,0],[0,0,0],[0,0,0],[0,0,0]];
 function path(b,db){const P=[];for(let i=0;i<5;i++)P.push(pos(i,b[i],db[i]));for(let i=0;i<4;i++)leg(P[i],P[i+1],K.T[i+1]-K.T[i],L[i]);
  const j=[0,1,2].map(i=>wrap(L[i+1][1]-L[i][2])),V=[[L[0][0],L[0][1]]];for(let i=1;i<4;i++)V.push([(L[i-1][0]+L[i][0])/2,L[i-1][2]+j[i-1]/2]);V.push([L[3][0],L[3][2]]);return{P,v:L.map(l=>l[0]),j,V}}
 const R7=[7.1,95.6],l0=[0,0,0];
 // e: {add:[5 Hz], scale:number, sf:scatter Hz}. x: free bearings then timing departures. k: ring held fixed at bearing bk
 function resid(x,k,bk,e,r){const b=[];let q=0;for(let i=0;i<5;i++)b.push(i===k?bk:x[q++]);const db=x.slice(4,9),z=path(b,db);let n=0;
  for(let i=0;i<3;i++)r[n++]=(z.v[i+1]-z.v[i])/KT/10;for(let i=0;i<3;i++)r[n++]=z.j[i]/D/5;for(let i=0;i<5;i++)r[n++]=db[i]/29;
  const pr=[];for(let i=0;i<5;i++){const f=freq(i,z.P[i][0],z.P[i][1],z.V[i][0],z.V[i][1],e.scale)+150+e.add[i];pr.push(f);r[n++]=(K.BFO[i]-f)/e.sf}
  for(let i=0;i<4;i++){const s=z.v[i]/KT;r[n++]=max(s-520,0)/5;r[n++]=max(330-s,0)/5}
  leg(R7,z.P[0],1,l0);r[n++]=max(l0[0]/1852-622,0)/20;z.pr=pr;z.b=b;return z}
 const NR=25,NX=9,ST=[1e-4,1e-4,1e-4,1e-4,.01,.01,.01,.01,.01];
 function solve(k,bk,e,x0,maxit=40){let x=Float64Array.from(x0),r=new Float64Array(NR),t=new Float64Array(NR);resid(x,k,bk,e,r);let F=0;for(const v of r)F+=v*v;let lam=1e-3;const J=[];for(let j=0;j<NX;j++)J.push(new Float64Array(NR));
  for(let it=0;it<maxit;it++){for(let j=0;j<NX;j++){const s=x[j];x[j]=s+ST[j];resid(x,k,bk,e,t);x[j]=s;for(let i=0;i<NR;i++)J[j][i]=(t[i]-r[i])/ST[j]}
   const N=[],g=[];for(let a=0;a<NX;a++){N.push(new Float64Array(NX));let s=0;for(let i=0;i<NR;i++)s+=J[a][i]*r[i];g.push(-s);for(let b=0;b<=a;b++){s=0;for(let i=0;i<NR;i++)s+=J[a][i]*J[b][i];N[a][b]=s;N[b][a]=s}}
   let done=false,ok=false;for(let tr=0;tr<12;tr++){const M=N.map((q,a)=>{const w=Array.from(q);w[a]+=lam*(N[a][a]+1e-9);w.push(g[a]);return w});
    for(let a=0;a<NX;a++){let p=a;for(let b=a+1;b<NX;b++)if(Math.abs(M[b][a])>Math.abs(M[p][a]))p=b;[M[a],M[p]]=[M[p],M[a]];for(let b=a+1;b<NX;b++){const f=M[b][a]/M[a][a];for(let q=a;q<=NX;q++)M[b][q]-=f*M[a][q]}}
    const d=new Float64Array(NX);for(let a=NX-1;a>=0;a--){let s=M[a][NX];for(let q=a+1;q<NX;q++)s-=M[a][q]*d[q];d[a]=s/M[a][a]}
    const y=Float64Array.from(x);for(let a=0;a<NX;a++)y[a]+=max(-15,min(15,d[a]));let bad=false;for(let a=0;a<4;a++)if(!(y[a]>-4&&y[a]<184))bad=true;
    let f=Infinity;if(!bad){resid(y,k,bk,e,t);f=0;for(const v of t)f+=v*v}
    if(f<F){ok=true;done=F-f<1e-5*(1+F);x=y;r.set(t);F=f;lam=max(lam/10,1e-9);break}lam*=6}
   if(!ok||done)break}
  const z=resid(x,k,bk,e,r);z.x=x;z.chi=F;z.k=k;return z}
 // put solver output into plain numbers; carry the path on 8.5 minutes to the 7th ring's time
 function out(z){const[la,lo]=z.P[4],d=(K.T[5]-K.T[4])*z.V[4][0]/6371000;return{chi:z.chi,k:z.k,b:z.b,f0:z.P.map((p,i)=>freq(i,p[0],p[1],z.V[i][0],z.V[i][1],1)+150),P:z.P,v:z.v.map(s=>s/KT),turn:z.j.map(s=>s/D),pr:z.pr,db:Array.from(z.x.slice(4)),p7:dest(la,lo,z.V[4][1]/D,d)}}
 // lowest misfit any mix of the controls inside their limits can give at one place (used for the reach, computed beforehand)
 function reachAt(k,bk,sf,b0,u0,maxit=60,LO=[-5,-2,-6,-.6,0,-100,-7,-5],HI=[13,2,6,.6,2,100,7,5]){const n=18,un=u=>{const v=LO.map((l,i)=>(l+HI[i])/2+(HI[i]-l)/2*sin(u[i]));return{off:v[0],gate:v[1],drift:v[2],scale:v[3],speed:v[4],climb:v[5],perth:v[6],clock:v[7],phase:u[8]*84.4/(2*PI),sf}};
  const st=ST.concat(Array(9).fill(1e-4)),R=(x,r)=>resid(x,k,bk,errors(un(x.slice(9))),r);let x=Float64Array.from([...b0,...u0]),r=new Float64Array(NR),t=new Float64Array(NR);R(x,r);let F=r.reduce((a,v)=>a+v*v,0),lam=1e-2;
  for(let it=0;it<maxit;it++){const J=[];for(let j=0;j<n;j++){const s=x[j];x[j]=s+st[j];R(x,t);x[j]=s;J.push(t.map((v,i)=>(v-r[i])/st[j]))}
   const N=J.map(a=>J.map(b=>{let s=0;for(let i=0;i<NR;i++)s+=a[i]*b[i];return s})),g=J.map(a=>{let s=0;for(let i=0;i<NR;i++)s-=a[i]*r[i];return s});let ok=false,dn=false;
   for(let tr=0;tr<10;tr++){const M=N.map((q,a)=>{const w=q.slice();w[a]+=lam*(N[a][a]+(a<4?.01:a<9?1e-4:.1));w.push(g[a]);return w});
    for(let a=0;a<n;a++){let p=a;for(let b=a+1;b<n;b++)if(Math.abs(M[b][a])>Math.abs(M[p][a]))p=b;[M[a],M[p]]=[M[p],M[a]];for(let b=a+1;b<n;b++){const f=M[b][a]/M[a][a];for(let q=a;q<=n;q++)M[b][q]-=f*M[a][q]}}
    const d=Array(n).fill(0);for(let a=n-1;a>=0;a--){let s=M[a][n];for(let q=a+1;q<n;q++)s-=M[a][q]*d[q];d[a]=s/M[a][a]}
    const y=Float64Array.from(x);for(let a=0;a<n;a++){const c=a<4?15:a<9?60:.7;y[a]+=max(-c,min(c,d[a]))}let f=Infinity;if([0,1,2,3].every(a=>y[a]>-4&&y[a]<184)){R(y,t);f=t.reduce((a,v)=>a+v*v,0)}
    if(f<F){ok=true;dn=F-f<1e-5*(1+F);x=y;r.set(t);F=f;lam=max(lam/8,1e-7);break}lam*=5}
   if(!ok||dn)break}
  const e=un(x.slice(9)),z=R(x,r);z.x=x;z.chi=F;z.k=k;z.e=e;return z}
 const seq=(a,b,s)=>{const r=[];for(let x=a;x<=b+1e-9;x+=s)r.push(x);return r},start=(t,a)=>[0,1,2,3].map(i=>a+(t-a)*i/4).concat([0,0,0,0,0]);
 // family of paths ending at each place on the 00:11 ring; every place is reached from two starts and from its neighbours
 function family(e,list,starts){const S=list.map(t=>{let m=null;for(const a of starts){const z=solve(4,t,e,start(t,a));if(!m||z.chi<m.chi)m=z}return m});
  const pass=ids=>{for(let n=1;n<ids.length;n++){const i=ids[n],p=S[ids[n-1]];if(S[i].chi<.5)continue;const z=solve(4,list[i],e,p.x);if(z.chi<S[i].chi-1e-4)S[i]=z}};const u=list.map((_,i)=>i);pass(u);pass(u.reverse());return S}
 // the same fit with a place on ring k held fixed
 function ringFit(k,e,S,list){const xs=S.map(z=>({b:z.b[k],x:z.b.filter((_,i)=>i!==k).concat(Array.from(z.x.slice(4))),chi:z.chi}));
  const near=t=>xs.map(q=>[Math.abs(q.b-t)*3+q.chi*.2,q]).sort((a,b)=>a[0]-b[0]).slice(0,2).map(q=>q[1]);
  const R=list.map(t=>{let m=null;for(const s of near(t)){const z=solve(k,t,e,s.x,25);if(!m||z.chi<m.chi)m=z}return m});
  const pass=ids=>{for(let n=1;n<ids.length;n++){const i=ids[n],p=R[ids[n-1]];const z=solve(k,list[i],e,p.x,25);if(z.chi<R[i].chi-1e-4)R[i]=z}};const u=list.map((_,i)=>i);pass(u);pass(u.reverse());return R}
 // error settings to hertz at each handshake
 const errors=s=>{const h=K.shape,q=i=>s.off+s.gate+s.drift/6*h.drift[i]+s.climb/100*h.climb[i]+s.perth/7*h.perth[i]+s.clock/5*h.clock[i]+s.speed/2*K.sens[i]*sin(K.ph0[i]+2*PI*s.phase/84.4);
  return{add:[0,1,2,3,4].map(q),scale:1+s.scale/100,sf:s.sf||4.3}};
 return{reachAt,ring,solve,out,family,ringFit,errors,seq,start,pos}}

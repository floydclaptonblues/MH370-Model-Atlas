// Fits every place on every ring for one setting of the errors. Runs in a worker so the sliders stay smooth.
function makeFitter(K){
 const M=makeModel(K),refs={},LISTS=[[44,112],[60,126],[72,146],[82,160]];
 const spline=(x0,h,y)=>{const n=y.length,u=Array(n).fill(0),m=Array(n).fill(0);for(let i=1;i<n-1;i++){const p=.5*m[i-1]+2;m[i]=-.5/p;u[i]=(3*(y[i+1]-2*y[i]+y[i-1])-.5*u[i-1])/p}for(let i=n-2;i>=0;i--)m[i]=m[i]*m[i+1]+u[i];return x=>{const q=(x-x0)/h,i=Math.max(0,Math.min(n-2,Math.floor(q))),t=q-i,a=1-t;return a*y[i]+t*y[i+1]+((a*a*a-a)*m[i]+(t*t*t-t)*m[i+1])/6}};
 const mean=v=>v.reduce((a,b)=>a+b)/v.length,brg=(i,p)=>{const D=Math.PI/180,[a,o]=K.sub[i],d=(p[1]-o)*D,y=Math.sin(d)*Math.cos(p[0]*D),x=Math.cos(a*D)*Math.sin(p[0]*D)-Math.sin(a*D)*Math.cos(p[0]*D)*Math.cos(d);return Math.atan2(y,x)/D};
 function south(e,step){const lo=100,hi=170,l=M.seq(lo,hi,step),Z=M.family(e,l,[90,75]),S=Z.map(M.out),sp=f=>spline(lo,step,S.map(f)),fc=sp(s=>s.chi),fv=sp(s=>mean(s.v)),fb=sp(s=>brg(5,s.p7));
  const lat=[],lon=[],chi=[],v=[],b4=[];let bi=0;for(let b=lo;b<=hi+1e-9;b+=.25){const p=M.pos(5,fb(b),0);b4.push(b);lat.push(p[0]);lon.push(p[1]);chi.push(Math.max(0,fc(b)));v.push(fv(b));if(chi.at(-1)<chi[bi])bi=chi.length-1}
  let bb=b4[bi],bc=chi[bi];for(let b=bb-.25;b<=bb+.25;b+=.01)if(b>=lo&&b<=hi&&fc(b)<bc){bc=fc(b);bb=b}
  const near=Z[Math.round((bb-lo)/step)]||Z[0],z=M.solve(4,bb,e,near.x),best=M.out(z);
  const rg=d=>{const o=lat.filter((_,i)=>chi[i]<=best.chi+d);return o.length?[Math.min(...o),Math.max(...o)]:[best.p7[0],best.p7[0]]};
  return{Z,seven:{lat,lon,chi,v},best,s1:rg(1),s2:rg(2.71)}}
 const ref=sf=>refs[sf]??=south(M.errors({off:0,gate:0,drift:0,scale:0,speed:0,phase:0,climb:0,perth:0,clock:0,sf}),1);
 return function(s,fine){const e=M.errors(s),r0=ref(e.sf),S=south(e,fine?1:2.5),st=fine?2:4,rings=[];
  LISTS.forEach(([a,b],k)=>{const l=M.seq(a,b,st),R=M.ringFit(k,e,S.Z,l),fc=spline(a,st,R.map(z=>z.chi)),fv=spline(a,st,R.map(z=>mean(M.out(z).v))),o={lat:[],lon:[],chi:[],v:[]};
   for(let q=a;q<=l.at(-1)+1e-9;q+=.5){const p=M.pos(k,q,0);o.lat.push(p[0]);o.lon.push(p[1]);o.chi.push(Math.max(0,fc(q)));o.v.push(fv(q))}rings.push(o)});
  // 00:11 ring: the same paths, read at 00:11
  {const n=S.seven.chi.length,o={lat:[],lon:[],chi:S.seven.chi,v:S.seven.v};for(let i=0;i<n;i++){const p=M.pos(4,100+i*.25,0);o.lat.push(p[0]);o.lon.push(p[1])}rings.push(o)}
  rings.push(S.seven);
  const N=M.family(e,M.seq(16,64,fine?8:16),[60,85]).map(M.out).reduce((a,b)=>a.chi<b.chi?a:b);
  const B=S.best;return{s,fine,ref:Math.min(r0.best.chi,B.chi),ref0:r0.best.chi,base:{lat:r0.seven.lat,chi:r0.seven.chi,best:r0.best.p7},rings,s1:S.s1,s2:S.s2,
   best:{p7:B.p7,chi:B.chi,v:mean(B.v),P:B.P,pr:B.pr,f0:B.f0},north:{chi:N.chi,lat:N.p7[0],v:mean(N.v)}}}}

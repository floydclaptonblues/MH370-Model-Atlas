/* Saved-history display only. No flight model, optimizer or satellite scorer. */
(function(root){
  'use strict';
  const NUMBER_FIELDS=['alt_m','mach','fuel_kg','bank_deg','speed_kt','tas_kt','up_mps'];
  const finite=x=>typeof x==='number'&&Number.isFinite(x);
  function normalizeDataset(raw){
    if(!raw||raw.schema_version!==1||!Array.isArray(raw.columns)||!Array.isArray(raw.flights))throw new Error('Unsupported saved-history format.');
    const required=['t','lat','lon','alt_m','mach','fuel_kg','bank_deg'];
    for(const name of required)if(!raw.columns.includes(name))throw new Error('Missing saved-history column: '+name);
    const origin=Date.parse(raw.time_origin_utc);
    if(!Number.isFinite(origin))throw new Error('The saved-history time origin is unavailable.');
    const seen=new Set();
    const flights=raw.flights.map(f=>{
      if(!f.id||seen.has(f.id))throw new Error('Duplicate or missing history identity.');
      seen.add(f.id);
      if(!Array.isArray(f.points)||f.points.length<2)throw new Error('A history needs at least two retained states.');
      const points=f.points.map((row,i)=>{
        if(!Array.isArray(row)||row.length!==raw.columns.length)throw new Error('Invalid saved-state row.');
        const p=Object.fromEntries(raw.columns.map((name,j)=>[name,row[j]]));
        for(const k of ['t','lat','lon','alt_m'])if(!finite(p[k]))throw new Error('A position or timestamp is missing.');
        if(Math.abs(p.lat)>90||Math.abs(p.lon)>180)throw new Error('Invalid saved coordinates.');
        if(i&&p.t<=f.points[i-1][raw.columns.indexOf('t')])throw new Error('Saved timestamps must increase.');
        return p;
      });
      const events=(f.events||[]).filter(e=>finite(e.t)&&e.t>=points[0].t&&e.t<=points[points.length-1].t);
      const contacts=events.filter(e=>e.kind==='contact'||e.kind==='satellite_contact');
      return {...f,points,events,contacts};
    });
    if(!flights.length)throw new Error('No saved histories were found.');
    return {...raw,flights,origin};
  }
  function sampleAt(points,t){
    if(!points.length)return null;
    if(t<=points[0].t)return {...points[0],exact:true,lower:0,upper:0};
    const last=points.length-1;
    if(t>=points[last].t)return {...points[last],exact:true,lower:last,upper:last};
    let lo=0,hi=last;
    while(hi-lo>1){const mid=(lo+hi)>>1;if(points[mid].t<=t)lo=mid;else hi=mid;}
    if(points[lo].t===t)return {...points[lo],exact:true,lower:lo,upper:lo};
    const a=points[lo],b=points[hi],q=(t-a.t)/(b.t-a.t);
    const p={t,lat:a.lat+(b.lat-a.lat)*q,lon:a.lon+(b.lon-a.lon)*q,exact:false,lower:lo,upper:hi};
    for(const k of NUMBER_FIELDS)p[k]=finite(a[k])&&finite(b[k])?a[k]+(b[k]-a[k])*q:null;
    p.track_deg=finite(a.track_deg)&&finite(b.track_deg)?(a.track_deg+(((b.track_deg-a.track_deg+540)%360)-180)*q+360)%360:null;
    return p;
  }
  function utcAt(origin,t){
    const d=new Date(origin+Math.round(t)*1000);
    return {clock:d.toISOString().slice(11,19),date:d.getUTCDate()+' March 2014'};
  }
  function phaseAt(flight,t){
    const last=flight.points[flight.points.length-1];
    if(t>=last.t)return {title:'End of the saved powered history',text:'Playback stops at the recorded fuel event. The aircraft is still airborne.'};
    const active=flight.events.find(e=>finite(e.end_t)&&t>=e.t&&t<=e.end_t);
    if(active)return {title:active.label,text:'The ball and every readout follow this same saved flight.'};
    const next=flight.events.filter(e=>e.t>t).sort((a,b)=>a.t-b.t)[0];
    return {title:'Following '+flight.id,text:next?'Next marked event: '+next.label+' at '+next.clock+' UTC.':'Following the remaining saved positions to the fuel event.'};
  }
  const Core={normalizeDataset,sampleAt,utcAt,phaseAt};
  if(typeof module!=='undefined'&&module.exports)module.exports=Core;
  root.MathBallPlaybackCore=Core;
  if(!root.document)return;
  function init(){
    const panel=document.getElementById('math-ball');if(!panel)return;
    const el=id=>document.getElementById('mb-'+id);
    const selection=el('flight'),play=el('play'),restart=el('restart'),rate=el('rate'),slider=el('scrub');
    let data=null,flight=null,currentTime=0,playing=false,raf=0,lastTick=0,lastPaint=0,scene=null,loading=false;
    const fmt=(x,d=0)=>finite(x)?x.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}):'—';
    function setStatus(title,text){el('status-title').textContent=title;el('status-text').textContent=text;}
    function render(){
      if(!flight)return;
      const point=sampleAt(flight.points,currentTime),utc=utcAt(data.origin,currentTime);
      el('clock').textContent=utc.clock;el('date').textContent=utc.date+' UTC';
      el('height').textContent=fmt(point.alt_m/0.3048);el('height-m').textContent=fmt(point.alt_m)+' m · WGS-84 height';
      el('mach').textContent=fmt(point.mach,3);el('mach-note').textContent=finite(point.mach)?'Speed / local speed of sound':'Not retained at this state';
      el('fuel').textContent=fmt(finite(point.fuel_kg)?point.fuel_kg/1000:null,2);el('fuel-kg').textContent=finite(point.fuel_kg)?fmt(point.fuel_kg)+' kg of fuel':'Not retained at this state';
      el('location').textContent=fmt(Math.abs(point.lat),3)+'°'+(point.lat<0?'S':'N')+' · '+fmt(Math.abs(point.lon),3)+'°'+(point.lon<0?'W':'E')+' · Bank angle: '+(finite(point.bank_deg)?fmt(point.bank_deg,1)+'°':'not retained');
      el('interpolation').textContent=point.exact?'At a retained model state':'Display interpolation between retained model states';
      slider.value=String(currentTime);slider.setAttribute('aria-valuetext',utc.clock+' UTC; height '+fmt(point.alt_m/0.3048)+' feet; Mach '+fmt(point.mach,3));
      const state=phaseAt(flight,currentTime);setStatus(state.title,state.text);
      if(scene)scene.setTime(currentTime);
    }
    function pause(announce){
      playing=false;if(raf)cancelAnimationFrame(raf);raf=0;
      play.textContent='Play';play.setAttribute('aria-pressed','false');
      if(announce)el('announce').textContent='Playback paused at '+utcAt(data.origin,currentTime).clock+' UTC.';
    }
    function tick(now){
      if(!playing)return;
      if(lastTick)currentTime=Math.min(flight.points[flight.points.length-1].t,currentTime+(now-lastTick)/1000*Number(rate.value));
      lastTick=now;
      const ended=currentTime>=flight.points[flight.points.length-1].t;
      if(now-lastPaint>=40||ended){render();lastPaint=now;}
      if(ended){pause(false);play.textContent='Replay';el('announce').textContent='End of saved history. The last state is airborne at the recorded fuel event.';}else raf=requestAnimationFrame(tick);
    }
    function begin(){
      if(!flight)return;
      if(currentTime>=flight.points[flight.points.length-1].t)currentTime=flight.points[0].t;
      playing=true;lastTick=0;lastPaint=0;play.textContent='Pause';play.setAttribute('aria-pressed','true');
      el('announce').textContent='Playing '+flight.label+' at '+rate.value+' times recorded time.';
      raf=requestAnimationFrame(tick);
    }
    function choose(id){
      pause(false);flight=data.flights.find(f=>f.id===id)||data.flights[0];selection.value=flight.id;
      currentTime=flight.points[0].t;
      slider.min=String(currentTime);slider.max=String(flight.points[flight.points.length-1].t);slider.step='any';
      el('start').textContent=utcAt(data.origin,currentTime).clock+' · 7 March';
      const end=utcAt(data.origin,flight.points[flight.points.length-1].t);
      el('end').textContent=end.clock+' · '+end.date.replace(' 2014','');
      el('history').textContent=flight.label+' · '+fmt(flight.source_row_count)+' original saved rows · '+fmt(flight.point_count||flight.points.length)+' displayed states.';
      el('contacts').replaceChildren();
      flight.events.forEach(event=>{
        const button=document.createElement('button');button.type='button';button.textContent=event.label;
        button.title=event.clock+' UTC';button.addEventListener('click',()=>{pause(false);currentTime=event.t;render();el('announce').textContent=event.label+', '+event.clock+' UTC.';});
        el('contacts').appendChild(button);
      });
      if(scene)scene.setFlight(flight);
      render();el('announce').textContent='Loaded '+flight.label+'.';
    }
    async function load(){
      if(loading)return;loading=true;el('retry').hidden=true;setStatus('Loading saved flights','Reading the retained flight histories.');
      try{
        const response=await fetch('data/mathball-playback/six-histories.json?v=20261203');
        if(!response.ok)throw new Error('The saved-history file could not be loaded.');
        data=normalizeDataset(await response.json());
        data.flights.forEach(f=>f.events.forEach(e=>{e.clock=utcAt(data.origin,e.t).clock;}));
        if(typeof root.MathBallScene!=='function')throw new Error('The playback drawing component could not be loaded.');
        scene=new root.MathBallScene(el('canvas'));
        selection.replaceChildren();data.flights.forEach(f=>{const option=document.createElement('option');option.value=f.id;option.textContent=f.label;selection.appendChild(option);});
        for(const ctl of [selection,play,restart,rate,slider])ctl.disabled=false;
        el('count').textContent=data.flights.length+' saved histories';
        choose(data.flights[0].id);
      }catch(error){setStatus('Playback is unavailable',error.message+' You can retry or open the Flight Histories page.');el('retry').hidden=false;}
      finally{loading=false;}
    }
    play.addEventListener('click',()=>playing?pause(true):begin());
    restart.addEventListener('click',()=>{pause(false);currentTime=flight.points[0].t;render();el('announce').textContent='Returned to the first saved state.';});
    selection.addEventListener('change',()=>choose(selection.value));
    slider.addEventListener('input',()=>{pause(false);const value=Number(slider.value),last=flight.points[flight.points.length-1].t;currentTime=Math.abs(value-last)<1e-6?last:value;render();});
    rate.addEventListener('change',()=>{lastTick=0;el('announce').textContent='Playback speed '+rate.value+' times recorded time.';});
    el('retry').addEventListener('click',load);
    panel.querySelectorAll('[data-mb-view]').forEach(button=>button.addEventListener('click',()=>{
      if(!scene)return;scene.setView(button.dataset.mbView);
      panel.querySelectorAll('[data-mb-view]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
      const descriptions={oblique:'A three-dimensional view of the selected saved flight, with height magnified forty times.',map:'A north-up map of the selected saved flight, at its saved latitude and longitude.',profile:'A chart of recorded model height against UTC time for the selected saved flight.'};
      el('canvas').setAttribute('aria-label',descriptions[button.dataset.mbView]+' An amber ball marks the current aircraft state.');
      el('view-help').textContent=button.dataset.mbView==='oblique'?'Drag to rotate · Arrow keys when focused':button.dataset.mbView==='map'?'North is up · Height is shown in the readout':'Height against recorded time · No vertical magnification';
    }));
    el('reset-view').addEventListener('click',()=>{if(scene)scene.resetView();});
    document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause(true);});
    root.addEventListener('pagehide',()=>pause(false));
    if('IntersectionObserver' in root){
      const observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){observer.disconnect();load();}},{rootMargin:'350px'});observer.observe(panel);
    }else load();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})(typeof window!=='undefined'?window:globalThis);

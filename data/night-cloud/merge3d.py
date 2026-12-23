# Merged satellite frames, weather overlay and cloud heights. Method: DECLARATION_ADDENDUM_MERGE_AND_3D.md (commit ed5039c1).
import sys,glob,os,json,csv,datetime as dt,numpy as np
from scipy.io import netcdf_file
import contourpy
D,ERA,RINGS,OUT=sys.argv[1:5]
LA0,LA1,LO0,LO1,ST=-50.0,-5.0,80.0,110.0,0.2
glat=np.arange(LA0+ST/2,LA1,ST); glon=np.arange(LO0+ST/2,LO1,ST); ny,nx=len(glat),len(glon)
z=np.load(ERA); elat,elon,lev=z['lat'],z['lon'],z['levels']; sf=z['sf']; pl=z['pl']
T0=dt.datetime(2014,3,7,15)
def tw(hours): k=int(np.clip(np.floor(hours),0,11)); return k,float(np.clip(hours-k,0,1))
def bil(a,la,lo):
    iy=np.clip((la-elat[0])/(elat[1]-elat[0]),0,len(elat)-1.001); ix=np.clip((lo-elon[0])/(elon[1]-elon[0]),0,len(elon)-1.001)
    y0=iy.astype(int);x0=ix.astype(int);fy=(iy-y0)[:,None];fx=(ix-x0)[None,:]
    return a[y0][:,x0]*(1-fy)*(1-fx)+a[y0+1][:,x0]*fy*(1-fx)+a[y0][:,x0+1]*(1-fy)*fx+a[y0+1][:,x0+1]*fy*fx
def sfc(field,hours,la=glat,lo=glon): k,ft=tw(hours); return bil((1-ft)*sf[k,:,:,field]+ft*sf[k+1,:,:,field],la,lo)
sea=sfc(6,0)<0.5
ring=[r for r in json.load(open(RINGS))['rings'] if r['t'].startswith('2014-03-08T00:19')][0]
def ang(la,lo):
    a,b=np.radians(la),np.radians(lo);c0,c1=np.radians(ring['clat']),np.radians(ring['clon'])
    return np.degrees(np.arccos(np.clip(np.sin(a)*np.sin(c0)+np.cos(a)*np.cos(c0)*np.cos(b-c1),-1,1)))
fine=np.arange(80,115,0.01); arclon=np.array([fine[np.argmin(np.abs(ang(la,fine)-ring['theta']))] for la in glat])
near=np.abs(glon[None,:]-arclon[:,None])<=2.0
w=np.cos(np.radians(glat))[:,None]*np.ones((1,nx))
BANDS=[(-25,-20),(-30,-25),(-33,-30),(-35,-33),(-37,-35),(-40,-37)]
PUB={'MTSAT2':145.0,'KALPANA1':74.0,'FY2D':86.5,'FY2E':105.0,'MET7':57.5}
# Kalpana-1 count -> temperature table from its paired 00:30 frame
r=netcdf_file(D+'/KALPANA1_20140308_003000_B02_MAG1_RAW.nc','r',mmap=False).variables['data'].data[0].astype('f8').ravel()
t=netcdf_file(D+'/KALPANA1_20140308_003000_B02_MAG1_TEMP.nc','r',mmap=False).variables['data'].data[0].astype('f8').ravel()
KT=np.full(1024,np.nan); 
for c in np.unique(r): KT[int(c)]=t[r==c][0]
kvalid=np.where(np.isfinite(KT)&(KT>150))[0]
def subsat(la,lo):
    ok=(np.abs(la)<=90)&(np.abs(lo)<=360); j=np.argmax(ok.sum(axis=1)>600) if (ok.sum(axis=1)>600).any() else np.argmax(ok.sum(axis=1))
    rows=np.where(ok.sum(axis=1)>600)[0]; j=rows[np.argmax(la[rows].mean(axis=1,where=ok[rows]))]
    l=lo[j][ok[j]]; d=np.abs(np.gradient(l)); x=np.arange(len(l)); c=np.polyfit(x,d,2); xm=-c[1]/(2*c[0]); return float(np.interp(xm,x,l))
def grid(p):
    b=os.path.basename(p); sat=b.split('_')[0]; f=netcdf_file(p,'r',mmap=False); v=f.variables
    la2=v['lat'].data.astype('f8'); lo2=v['lon'].data.astype('f8'); d=v['data'].data[0].astype('f8')
    if b.endswith('RAW.nc'): c=np.clip(d,0,1023).astype(int); d=np.where((c>=kvalid.min())&(c<=kvalid.max()),np.interp(c,kvalid,KT[kvalid]),np.nan)
    tt=dt.datetime(1970,1,1)+dt.timedelta(seconds=int(v['time'].data[0]))
    la,lo,t=la2.ravel(),lo2.ravel(),d.ravel()
    ok=(la>LA0)&(la<LA1)&(lo>LO0)&(lo<LO1)&(t>150)&(t<340)
    idx=((la[ok]-LA0)/ST).astype(int)*nx+((lo[ok]-LO0)/ST).astype(int)
    s=np.bincount(idx,weights=t[ok],minlength=ny*nx); n=np.bincount(idx,minlength=ny*nx)
    return sat,tt,np.where(n>0,s/np.maximum(n,1),np.nan).reshape(ny,nx),subsat(la2,lo2)
files=[p for p in sorted(glob.glob(D+'/*.nc')) if os.path.basename(p).split('_')[0] in PUB and (p.endswith('TEMP.nc') or (p.endswith('MAG1_RAW.nc') and 'KALPANA1' in p))]
files=[p for p in files if not p.endswith('KALPANA1_20140308_003000_B02_MAG1_TEMP.nc')]
# Kalpana-1 frames at 17:00 and 17:30 UTC are not used.
files=[p for p in files if not (os.path.basename(p).startswith('KALPANA1_20140307_170000') or os.path.basename(p).startswith('KALPANA1_20140307_173000'))]
G=[grid(p) for p in files]
ss={}
for sat,tt,g,sl in G: ss.setdefault(sat,[]).append(sl)
SUB={}
for s,v in ss.items():
    m=float(np.median(v)); SUB[s]=m if abs(m-PUB[s])<=1.5 else PUB[s]; print('sub-satellite',s,'from grid %.2f'%m,'published',PUB[s],'used',SUB[s])
def zen(sat):
    g=np.arccos(np.cos(np.radians(glat))[:,None]*np.cos(np.radians(glon-SUB[sat]))[None,:]); return np.degrees(np.arctan2(np.sin(g),np.cos(g)-0.15127))
ZEN={s:zen(s) for s in SUB}
ORDER=['MTSAT2','KALPANA1','FY2D','FY2E','MET7']
slots=[dt.datetime(2014,3,7,16,30)+dt.timedelta(minutes=30*i) for i in range(19)]
levo=np.argsort(-lev); LV=lev[levo]                         # surface upward
def rh(T,q,p):
    esw=611.2*np.exp(17.67*(T-273.15)/(T-29.65)); esi=611.2*np.exp(22.46*(T-273.15)/(T-0.53)); es=np.where(T>=258.15,esw,esi)
    return 100*(q*p*100/(0.622+0.378*q))/es
c2lat=glat.reshape(-1,2).mean(axis=1) if ny%2==0 else None
ny2,nx2=ny//2,nx//2; lat4=glat[:ny2*2].reshape(ny2,2).mean(axis=1); lon4=glon[:nx2*2].reshape(nx2,2).mean(axis=1)
i4=np.clip(np.round((lat4-elat[0])/(elat[1]-elat[0])).astype(int),0,len(elat)-1); j4=np.clip(np.round((lon4-elon[0])/(elon[1]-elon[0])).astype(int),0,len(elon)-1)
lat5=np.arange(-49.75,-5,0.5); lon5=np.arange(80.25,110,0.5)
i5=np.clip(np.round((lat5-elat[0])/(elat[1]-elat[0])).astype(int),0,len(elat)-1); j5=np.clip(np.round((lon5-elon[0])/(elon[1]-elon[0])).astype(int),0,len(elon)-1)
VL=[p for p in (1000,950,925,900,875,850,800,750,700,600,500,400,300,250,200,150) if p in lev]; vi=[int(np.where(lev==p)[0][0]) for p in VL]
wla=np.arange(-6.5,-50,-3.0); wlo=np.arange(81.5,110,3.0)
out={'times':[],'sources':[],'bt':[],'top':[],'sat':[],'iso':[],'wind':[],'rows':[]}; xrows=[]
for sl in slots:
    use={}
    for sat,tt,g,_ in G:
        if abs((tt-sl).total_seconds())<=600 and (sat not in use or abs((tt-sl).total_seconds())<abs((use[sat][0]-sl).total_seconds())): use[sat]=(tt,g)
    if not use: continue
    best=np.full((ny,nx),np.nan); bz=np.full((ny,nx),999.0); src=np.zeros((ny,nx),int)
    for sat,(tt,g) in use.items():
        m=np.isfinite(g)&(ZEN[sat]<bz); best[m]=g[m]; bz[m]=ZEN[sat][m]; src[m]=ORDER.index(sat)+1
    hrs=(sl-T0).total_seconds()/3600.0; k,ft=tw(hrs)
    t2=sfc(1,hrs); deficit=t2-best; valid=sea&np.isfinite(best); cloud=valid&(deficit>=15); high=valid&(best<240)
    def share(mask,sel): d=(w*(valid&sel)).sum(); return 100*(w*(mask&sel)).sum()/d if d>0 else float('nan')
    r={'utc':sl.strftime('%Y-%m-%d %H:%M'),'sources':'+'.join(s for s in ORDER if s in use)}
    for a,b in BANDS:
        sel=near&((glat>=a)&(glat<b))[:,None]; nm='%d_%dS'%(-b,-a)
        r[nm+'_cloud_pct']=round(share(cloud,sel),1); r[nm+'_high_pct']=round(share(high,sel),1); r[nm+'_median_K']=round(float(np.nanmedian(best[valid&sel])),1)
        srcs,cnt=np.unique(src[valid&sel],return_counts=True); r[nm+'_main_source']=ORDER[srcs[np.argmax(cnt)]-1]
        if sl==dt.datetime(2014,3,8,0,30):
            x={'band':nm,'surface_air_K':round(float(np.nanmean(t2[valid&sel])),1)}
            for sat,(tt,g) in use.items(): x[sat+'_median_K']=round(float(np.nanmedian(g[valid&sel&np.isfinite(g)])),1); x[sat+'_view_angle_deg']=round(float(ZEN[sat][sel].mean()),0)
            xrows.append(x)
    out['rows'].append(r); out['times'].append(sl.isoformat()); out['sources'].append(r['sources'])
    out['bt'].append(best[::-1].astype('f4'))
    # heights on the 0.4 degree grid
    b4=np.nanmean(best[:ny2*2,:nx2*2].reshape(ny2,2,nx2,2),axis=(1,3)); sea4=sea[:ny2*2,:nx2*2].reshape(ny2,2,nx2,2).all(axis=(1,3))
    P=((1-ft)*pl[k]+ft*pl[k+1])[i4][:,j4][:,:,levo,:]                    # (ny2,nx2,L,6) surface upward
    Tp=P[...,0]; Zp=P[...,3]/9.80665; Rp=rh(Tp,P[...,4],LV[None,None,:])
    t24=sfc(1,hrs,lat4,lon4); bad=np.isnan(Tp); Tp=np.where(bad,t24[...,None],Tp); Zp=np.where(bad,1.0,Zp)   # levels below the surface carry no data
    Tc=np.concatenate([t24[...,None],Tp],axis=2); Zc=np.concatenate([np.zeros_like(t24)[...,None],np.maximum(Zp,1.0)],axis=2)
    for l in range(1,Zc.shape[2]): Zc[...,l]=np.maximum(Zc[...,l],Zc[...,l-1]+1)
    d4=t24-b4; obs=sea4&np.isfinite(b4)&(d4>=15)
    below=Tc<=b4[...,None]; first=np.argmax(below,axis=2); none=~below.any(axis=2); first=np.where(none,Tc.shape[2]-1,np.maximum(first,1))
    ii,jj=np.indices(first.shape); Ta,Tb=Tc[ii,jj,first-1],Tc[ii,jj,first]; Za,Zb=Zc[ii,jj,first-1],Zc[ii,jj,first]
    fr=np.clip((Ta-b4)/np.where(np.abs(Ta-Tb)<1e-6,1,Ta-Tb),0,1); h=np.where(none,Zc[...,-1],Za+fr*(Zb-Za))
    lowsat=(Rp>=95)&(Zp<3000); hl=np.max(np.where(lowsat,Zp,-1),axis=2); inf=sea4&np.isfinite(b4)&(d4>=8)&(d4<15)&(hl>0)
    code=np.zeros(first.shape,np.uint8); code[obs]=np.clip(np.round(h[obs]/200),1,99).astype(np.uint8); code[inf]=100+np.clip(np.round(hl[inf]/200),1,99).astype(np.uint8)
    out['top'].append(code[::-1])
    r['observed_top_km_arc_30_33S']=round(float(np.median(h[obs&(np.abs(lon4[None,:]-np.interp(lat4,glat,arclon)[:,None])<=2)&((lat4>=-33)&(lat4<-30))[:,None]]))/1000,1) if (obs&(np.abs(lon4[None,:]-np.interp(lat4,glat,arclon)[:,None])<=2)&((lat4>=-33)&(lat4<-30))[:,None]).any() else ''
    selinf=inf&(np.abs(lon4[None,:]-np.interp(lat4,glat,arclon)[:,None])<=2)&((lat4>=-40)&(lat4<-30))[:,None]
    selall=sea4&(np.abs(lon4[None,:]-np.interp(lat4,glat,arclon)[:,None])<=2)&((lat4>=-40)&(lat4<-30))[:,None]
    r['inferred_low_cloud_pct_arc_30_40S']=round(100*selinf.sum()/max(1,selall.sum()),1); r['inferred_low_top_km_arc_30_40S']=round(float(np.median(hl[selinf]))/1000,2) if selinf.any() else ''
    # reanalysis saturation on the 0.5 degree grid
    Q=((1-ft)*pl[k]+ft*pl[k+1])[i5][:,j5]; bits=np.zeros((len(lat5),len(lon5)),np.uint16)
    for n_,li in enumerate(vi): bits|=((rh(Q[:,:,li,0],Q[:,:,li,4],lev[li])>=95).astype(np.uint16)<<n_)
    out['sat'].append(bits[::-1])
    # overlay: isobars and winds
    sp=sfc(0,hrs,elat[(elat>=LA0)&(elat<=LA1)],elon[(elon>=LO0)&(elon<=LO1)])/100.0; lm=sfc(6,0,elat[(elat>=LA0)&(elat<=LA1)],elon[(elon>=LO0)&(elon<=LO1)])
    sp=np.where(lm<0.5,sp,np.nan); cg=contourpy.contour_generator(elon[(elon>=LO0)&(elon<=LO1)],elat[(elat>=LA0)&(elat<=LA1)],sp)
    iso=[]
    for L in range(980,1040,4):
        for ln in cg.lines(L):
            if len(ln)>=8: iso.append([L]+[round(float(v),2) for v in ln[::3].ravel()])
    out['iso'].append(iso)
    P2=(1-ft)*pl[k]+ft*pl[k+1]; wd=[]
    for name in ('10m',500,250):
        if name=='10m': u=sfc(3,hrs,wla[::-1],wlo)[::-1]; v=sfc(4,hrs,wla[::-1],wlo)[::-1]
        else: li=int(np.where(lev==name)[0][0]); u=bil(P2[:,:,li,1],wla[::-1],wlo)[::-1]; v=bil(P2[:,:,li,2],wla[::-1],wlo)[::-1]
        wd.append([[int(round(a)) for a in u.ravel()],[int(round(a)) for a in v.ravel()]])
    out['wind'].append(wd)
    print(r['utc'],r['sources'].ljust(34),[r['%d_%dS_cloud_pct'%(-b,-a)] for a,b in BANDS],[r['%d_%dS_median_K'%(-b,-a)] for a,b in BANDS],'inferred low %',r['inferred_low_cloud_pct_arc_30_40S'],r['inferred_low_top_km_arc_30_40S'],'obs top km',r['observed_top_km_arc_30_33S'],'satbits frac %.2f'%(bits>0).mean())
for nm,rows in (('MERGED_CLOUD_SHARE_BY_BAND.csv',out['rows']),('CROSS_CHECK_0030UTC_BY_SATELLITE.csv',xrows)):
    keys=[]; [keys.append(k_) for r_ in rows for k_ in r_ if k_ not in keys]
    with open(OUT+'/'+nm,'w',newline='') as fh: wr=csv.DictWriter(fh,fieldnames=keys); wr.writeheader(); wr.writerows(rows)
for x in xrows: print(x)
# level heights per 0.5-degree latitude row (time mean)
zl=(np.nanmean(pl[:,:,:,:,3],axis=(0,2))/9.80665)[i5][:,vi][::-1]
land5=(sfc(6,0,lat5,lon5)>=0.5)[::-1]
np.savez_compressed(OUT+'/merged.npz',bt=np.array(out['bt']),top=np.array(out['top']),sat=np.array(out['sat']),zl=zl.astype('f4'),land=(~sea)[::-1],arclon=arclon[::-1],times=out['times'],VL=VL,SUB=json.dumps(SUB))
json.dump({'times':out['times'],'sources':out['sources'],'iso':out['iso'],'wind':out['wind'],'rows':out['rows'],'VL':VL,'wla':list(map(float,wla)),'wlo':list(map(float,wlo)),'SUB':SUB},open(OUT+'/overlay.json','w'))

# Cloud evolution over the southern arc from MTSAT-2 infrared frames. Method: DECLARATION.md (commit 4a0b8ee9).
import sys,glob,os,json,datetime as dt,numpy as np,csv
from scipy.io import netcdf_file
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D,ERA,RINGS,OUT=sys.argv[1:5]
LA0,LA1,LO0,LO1,ST=-50.0,-5.0,80.0,110.0,0.2
glat=np.arange(LA0+ST/2,LA1,ST); glon=np.arange(LO0+ST/2,LO1,ST); ny,nx=len(glat),len(glon)
z=np.load(ERA); elat,elon=z['lat'],z['lon']; sf=z['sf']
def era(field,hours):                       # hours since 15:00 UTC 7 March; bilinear in space, linear in time
    k=int(np.clip(np.floor(hours),0,11)); ft=float(np.clip(hours-k,0,1))
    a=(1-ft)*sf[k,:,:,field]+ft*sf[k+1,:,:,field]
    iy=np.clip((glat-elat[0])/(elat[1]-elat[0]),0,len(elat)-1.001); ix=np.clip((glon-elon[0])/(elon[1]-elon[0]),0,len(elon)-1.001)
    y0=iy.astype(int);x0=ix.astype(int);fy=(iy-y0)[:,None];fx=(ix-x0)[None,:]
    return (a[y0][:,x0]*(1-fy)*(1-fx)+a[y0+1][:,x0]*fy*(1-fx)+a[y0][:,x0+1]*(1-fy)*fx+a[y0+1][:,x0+1]*fy*fx)
sea=era(6,0)<0.5
ring=[r for r in json.load(open(RINGS))['rings'] if r['t'].startswith('2014-03-08T00:19')][0]
def ang(la,lo):
    a,b=np.radians(la),np.radians(lo);c0,c1=np.radians(ring['clat']),np.radians(ring['clon'])
    return np.degrees(np.arccos(np.clip(np.sin(a)*np.sin(c0)+np.cos(a)*np.cos(c0)*np.cos(b-c1),-1,1)))
fine=np.arange(80,115,0.01); arclon=np.array([fine[np.argmin(np.abs(ang(la,fine)-ring['theta']))] for la in glat])
near=np.abs(glon[None,:]-arclon[:,None])<=2.0
w=np.cos(np.radians(glat))[:,None]*np.ones((1,nx))
BANDS=[(-25,-20),(-30,-25),(-33,-30),(-35,-33),(-37,-35),(-40,-37)]
rows=[];frames=[]
for p in sorted(glob.glob(D+'/MTSAT2_*B02_MAG1_TEMP.nc')):
    f=netcdf_file(p,'r',mmap=False)
    la=f.variables['lat'].data.astype('f8').ravel(); lo=f.variables['lon'].data.astype('f8').ravel(); t=f.variables['data'].data[0].astype('f8').ravel()
    tt=dt.datetime(1970,1,1)+dt.timedelta(seconds=int(f.variables['time'].data[0]))
    ok=(la>LA0)&(la<LA1)&(lo>LO0)&(lo<LO1)&(t>150)&(t<340)
    iy=((la[ok]-LA0)/ST).astype(int); ix=((lo[ok]-LO0)/ST).astype(int); idx=iy*nx+ix
    s=np.bincount(idx,weights=t[ok],minlength=ny*nx); n=np.bincount(idx,minlength=ny*nx)
    bt=np.where(n>0,s/np.maximum(n,1),np.nan).reshape(ny,nx)
    hrs=(tt-dt.datetime(2014,3,7,15)).total_seconds()/3600.0
    t2=era(1,hrs); deficit=t2-bt
    valid=sea&np.isfinite(bt)
    high=valid&(bt<240); cloud=valid&(deficit>=15)
    def share(mask,sel): 
        d=(w*(valid&sel)).sum(); return 100*(w*(mask&sel)).sum()/d if d>0 else float('nan')
    r={'utc':tt.strftime('%Y-%m-%d %H:%M'),'grid_cells_empty_pct':round(100*(~np.isfinite(bt)).mean(),2)}
    allsel=np.ones_like(valid)
    r['box_cloud_pct']=round(share(cloud,allsel),1); r['box_high_pct']=round(share(high,allsel),1)
    for a,b in BANDS:
        sel=near&((glat>=a)&(glat<b))[:,None]; nm='%d_%dS'%(-b,-a)
        r[nm+'_cloud_pct']=round(share(cloud,sel),1); r[nm+'_high_pct']=round(share(high,sel),1)
        r[nm+'_median_K']=round(float(np.nanmedian(bt[valid&sel])),1)
    rows.append(r); frames.append((tt,bt,cloud,high))
    print(r['utc'],r['grid_cells_empty_pct'],r['box_cloud_pct'],r['box_high_pct'],[r['%d_%dS_cloud_pct'%(-b,-a)] for a,b in BANDS])
with open(OUT+'/CLOUD_SHARE_BY_BAND.csv','w',newline='') as fh:
    wr=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
np.savez_compressed(OUT+'/frames.npz',bt=np.array([f[1] for f in frames],dtype='f4'),glat=glat,glon=glon,arclon=arclon,times=[f[0].isoformat() for f in frames])
land=~sea
def panel(ax,tt,bt,big=False):
    ax.imshow(bt,origin='lower',extent=[LO0,LO1,LA0,LA1],cmap='gray_r',vmin=190,vmax=300,aspect='auto',interpolation='nearest')
    ax.contour(glon,glat,land.astype(float),levels=[0.5],colors='#d08a2e',linewidths=0.8)
    ax.plot(arclon,glat,color='#2a78d6',lw=1.1 if not big else 1.6)
    for a in (-20,-25,-30,-33,-35,-37,-40): 
        i=np.argmin(np.abs(glat-a)); ax.plot([arclon[i]-0.6,arclon[i]+0.6],[a,a],color='#2a78d6',lw=0.8)
    ax.set_title(tt.strftime('%H:%M UTC %d Mar'),fontsize=9 if not big else 13)
    ax.set_xlim(LO0,LO1);ax.set_ylim(LA0,LA1);ax.tick_params(labelsize=7 if not big else 10)
hourly=[f for f in frames if f[0].minute==32]
fig,axs=plt.subplots(2,5,figsize=(17,11),sharex=True,sharey=True)
for ax,(tt,bt,c,h) in zip(axs.ravel(),hourly): panel(ax,tt,bt)
fig.suptitle('Cloud-top temperature over the southern arc, 7–8 March 2014 (MTSAT-2 infrared, 10.8 µm). White = cold, high cloud; dark = warm sea or low cloud. Blue line = 7th arc, ticks at 20, 25, 30, 33, 35, 37, 40°S.',fontsize=10)
fig.text(0.5,0.02,'Longitude °E',ha='center');fig.text(0.008,0.5,'Latitude',rotation=90,va='center')
fig.tight_layout(rect=[0.015,0.03,1,0.96]);fig.savefig(OUT+'/CLOUD_SHEET_HOURLY.png',dpi=110);plt.close(fig)
from PIL import Image
ims=[]
for tt,bt,c,h in frames:
    fig,ax=plt.subplots(figsize=(6.2,8.4));panel(ax,tt,bt,big=True);ax.set_xlabel('Longitude °E');ax.set_ylabel('Latitude')
    fig.tight_layout();fn=OUT+'/_f.png';fig.savefig(fn,dpi=90);plt.close(fig);ims.append(Image.open(fn).convert('P',palette=Image.ADAPTIVE,colors=64))
ims[0].save(OUT+'/CLOUD_ANIMATION.gif',save_all=True,append_images=ims[1:]+[ims[-1]]*3,duration=700,loop=0)
os.remove(OUT+'/_f.png')

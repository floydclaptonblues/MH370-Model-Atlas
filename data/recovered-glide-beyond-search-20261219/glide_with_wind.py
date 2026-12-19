import sys,json,math,numpy as np,pandas as pd
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from arc7_40000ft import new_signed_km
from shapely.geometry import shape;from shapely.ops import unary_union;from shapely import contains_xy
A=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),'')
d=pd.read_csv(A+'combined-endings/all_tested_end_states.csv');d=d[d.trk.notna()].reset_index(drop=True)
z=np.load(__import__('os').environ.get('ERA5_CACHE','extended_validated.npz'));TT=z['time'].astype(float);LA=z['lat'].astype(float);LO=z['lon'].astype(float);LEV=z['levels'].astype(float);PL=z['pl'];SF=z['sf']
g=9.80665;Rd=287.05;T37=16714.0
LNP=np.log(LEV*100)
def field(t,la,lo,p,var):
    """quadrilinear: time, lat, lon (vectors), log-pressure (vector)"""
    ft=np.clip((t-TT[0])/(TT[1]-TT[0]),0,len(TT)-1.001);it=int(ft);wt=ft-it
    fy=np.clip((la-LA[0])/(LA[1]-LA[0]),0,len(LA)-1.001);iy=fy.astype(int);wy=fy-iy
    fx=np.clip((lo-LO[0])/(LO[1]-LO[0]),0,len(LO)-1.001);ix=fx.astype(int);wx=fx-ix
    lp=np.log(p);il=np.clip(np.searchsorted(LNP,lp)-1,0,len(LEV)-2);wl=np.clip((lp-LNP[il])/(LNP[il+1]-LNP[il]),0,1)
    r=0
    for a,wa in ((0,1-wt),(1,wt)):
        for b,wb in ((0,1-wy),(1,wy)):
            for c,wc in ((0,1-wx),(1,wx)):
                for e,we in ((0,1-wl),(1,wl)): r=r+wa*wb*wc*we*PL[it+a,iy+b,ix+c,il+e,var]
    return r
# standard height->pressure/temperature from ERA5 geopotential at the state (column), reused along the glide (structure varies little)
def column(t,la,lo):
    P=np.array([field(t,np.array([la]),np.array([lo]),np.array([lv*100.0]),3)[0] for lv in LEV]);T=np.array([field(t,np.array([la]),np.array([lo]),np.array([lv*100.0]),0)[0] for lv in LEV])
    H=P/g;o=np.argsort(H);return H[o],np.log(LEV[o]*100),T[o]
g_=json.load(open(A+'mewtwo-reassessment-20261130/ga_phase2_display_subset.geojson'));cov=unary_union([shape(f['geometry']) for f in g_['features']]).buffer(0)
R=6371.0088;k=np.pi/180
OFF=np.arange(-45,46,5.0);rows=[]
for n,s in d.iterrows():
    gs=200.0;vs=s.vs;h=s.h;tr=math.radians(s.trk)
    # reaction 10 s on track, then 2 g pull-out
    x=gs*10*math.sin(tr);y=gs*10*math.cos(tr);Vt=math.hypot(gs,vs);gam=math.atan2(vs,gs)
    dh=Vt*Vt*(1-math.cos(gam))/(g*1.0);tp=gam*Vt/(g*1.0)
    x+=gs*0.7*tp*math.sin(tr);y+=gs*0.7*tp*math.cos(tr)
    h0=h-vs*10-dh;t0=T37+10+tp
    la0=s.lat+y/1000/110.574;lo0=s.lon+x/1000/(111.32*math.cos(math.radians(s.lat)))
    if h0<=200: continue
    H,LNPc,Tc=column(t0,la0,lo0)
    for LD in (15.0,17.0,19.0):
        hd=np.radians(s.trk+OFF);la=np.full(len(OFF),la0);lo=np.full(len(OFF),lo0);t=t0;zc=h0
        while zc>0:
            dz=min(150.0,zc);zm=zc-dz/2;p=math.exp(np.interp(zm,H,LNPc));T=np.interp(zm,H,Tc);rho=p/(Rd*T)
            tas=215*0.514444*math.sqrt(1.225/rho);dt=dz/(tas/LD)
            u=field(t,la,lo,np.full(len(OFF),p),1);v=field(t,la,lo,np.full(len(OFF),p),2)
            la=la+(tas*np.cos(hd)+v)*dt/1000/110.574;lo=lo+(tas*np.sin(hd)+u)*dt/1000/(111.32*np.cos(np.radians(la)));t+=dt;zc-=dz
        rows.append(pd.DataFrame(dict(i=n,set=s.set,LD=LD,off=OFF,lat=la,lon=lo,t_end=t,h_pull=h0,pull_loss=h-h0)))
    if n%500==0: print(n,flush=True)
e=pd.concat(rows,ignore_index=True)
e['arc_km']=new_signed_km(e.lat.values,e.lon.values)
e['searched']=contains_xy(cov,e.lon.values,e.lat.values)|((e.lat<=-25)&(e.lat>=-36)&(e.arc_km.abs()<=40.7))|((e.lat<=-33)&(e.lat>=-36)&(e.arc_km.abs()<=92.6))
e.to_csv('endpoints_wind.csv.gz',index=False,float_format='%.4f',compression='gzip');print('done',len(e))

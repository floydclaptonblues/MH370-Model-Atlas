import sys,json,numpy as np,pandas as pd
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from arc7_40000ft import new_signed_km
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely import contains_xy
A=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),'')
d=pd.read_csv(A+'combined-endings/all_tested_end_states.csv');print('no track stored, excluded:',d.trk.isna().sum());d=d[d.trk.notna()].reset_index(drop=True)
g=json.load(open(A+'mewtwo-reassessment-20261130/ga_phase2_display_subset.geojson'));cov=unary_union([shape(f['geometry']) for f in g['features']]).buffer(0)
R=6371.0088;k=np.pi/180
def dest(la,lo,b,dkm):
    p,l,bb,a=la*k,lo*k,b*k,dkm/R;p2=np.arcsin(np.sin(p)*np.cos(a)+np.cos(p)*np.sin(a)*np.cos(bb));return p2/k,(l+np.arctan2(np.sin(bb)*np.sin(a)*np.cos(p),np.cos(a)-np.sin(p)*np.sin(p2)))/k
rows=[]
for case,offs in (('along_track',np.arange(-45,46,5)),('forward_half',np.arange(-90,91,5))):
    for LD in (15,17,19):
        for o in offs:
            dist=np.maximum(d.h.values-1500,0)*LD/1000.0
            la,lo=dest(d.lat.values,d.lon.values,d.trk.values+o,dist)
            ad=new_signed_km(la,lo)
            searched=contains_xy(cov,lo,la)|((la<=-25)&(la>=-36)&(np.abs(ad)<=40.7))|((la<=-33)&(la>=-36)&(np.abs(ad)<=92.6))
            rows.append(pd.DataFrame(dict(case=case,LD=LD,off=o,set=d.set.values,i=np.arange(len(d)),lat=la,lon=lo,arc_km=ad,searched=searched,glide_km=dist)))
e=pd.concat(rows);e.to_csv('endpoints.csv.gz',index=False,float_format='%.4f',compression='gzip')
for case in ('along_track','forward_half'):
    x=e[e.case==case];u=x[~x.searched]
    ns=x.groupby('set').size();w=1/u.set.map(x.groupby('set').size())
    print('==',case,'endpoints',len(x),'unsearched %.1f%%'%(100*len(u)/len(x)),'| glide km %.0f-%.0f'%(x.glide_km.min(),x.glide_km.max()))
    u=u.assign(band=(np.floor(u.lat)).astype(int),w_state=1.0,w_set=w.values)
    t=u.groupby('band').agg(n=('lat','size'),share_state=('w_state','sum'),share_set=('w_set','sum'),beyond_med=('arc_km','median'),lon_med=('lon','median'))
    t.share_state/=t.share_state.sum();t.share_set/=t.share_set.sum();print(t.round(3).sort_index(ascending=False).to_string())
    print('unsearched beyond the arc: %.1f%%; distance beyond arc median %.0f km (5-95%%: %.0f-%.0f)'%(100*(u.arc_km>0).mean(),u.arc_km.median(),*np.percentile(u.arc_km,[5,95])))
    print('sets', x.set.value_counts().to_dict())

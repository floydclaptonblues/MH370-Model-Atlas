"""Read saved endings only; no trajectory integration.

Primary split declared before computing arrival counts: radius offset +/-60 km
from the original source generator's reference circle. +/-42 km is secondary.
Original segments remain intact; no point is chosen by its result.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
FIELDS=['GLORYS12V1','GLORYS2V4','ORAS5','C-GLORS']
R=6371.0088
TH,CLA,CLO=44.4701,.5345,64.4641

def hav(a,b,c,d):
    a,b,c,d=map(np.radians,(a,b,c,d))
    return 2*R*np.arcsin(np.sqrt(np.sin((c-a)/2)**2+np.cos(a)*np.cos(c)*np.sin((d-b)/2)**2))

def offset(la,lo):
    return hav(CLA,CLO,np.asarray(la),np.asarray(lo))-R*np.radians(TH)

seed=pd.read_csv(ROOT/'dense_seeds.csv')
seed['radial_offset_km']=offset(seed.lat,seed.lon)
for cut in [60,42]:
    seed[f'band_{cut}']=np.where(seed.radial_offset_km>cut,'outside',np.where(seed.radial_offset_km< -cut,'inside','near'))
seed.to_csv(ROOT/'dense_seeds_with_geometry.csv',index=False)
regions=pd.read_csv(ROOT/'basin_provenance_evidence_regions.csv').query('n_primary>0')
arch=pd.read_csv(ROOT/'02_region_arrivals.csv').query('tier=="primary" and hour==0 and radius_km==250')
archdest=pd.read_csv(ROOT/'05_destinations.csv').query('hour==0 and destination=="AUSTRALIA"')
follow=pd.read_csv(ROOT/'dense_object_followup.csv',low_memory=False).query('hour==0 and step_hours in [3,6]')
assert seed.object_id.is_unique
rows=[]; controls=0
for step in [6,3]:
    for field in FIELDS:
        for cls in ['b0','flap16']:
            e=pd.read_csv(ROOT/f'raw{step}'/f'{field}_{cls}_h00.csv')
            assert e.object_id.is_unique and len(e)==32000
            e=e.merge(seed,on=['object_id','source_id'],validate='one_to_one')
            assert np.allclose(e.lat0,e.lat,rtol=0,atol=1e-6)
            assert np.allclose(e.lon0,e.lon,rtol=0,atol=1e-6)
            f=follow[(follow.step_hours==step)&(follow.field==field)&(follow.cls==cls)]
            e=e.merge(f[['object_id','source_id','terminal_category','loss_day']],on=['object_id','source_id'],validate='one_to_one')
            coast=e.status.isin(['LAND_BEACHING','LAND_MASK_CONTACT'])
            for _,reg in regions.iterrows():
                if (cls=='b0')==(reg.region=='REUNION'):continue
                points=np.array([[float(x) for x in p.split(',')] for p in reg.points.split(';')])
                # Afloat/unevaluated records can have no terminal coordinates;
                # NaN then correctly makes the coastal-arrival test false.
                dist=np.min(np.stack([hav(e.end_lat.to_numpy(),e.end_lon.to_numpy(),la,lo) for la,lo in points]),axis=0)
                hit=coast&(dist<=250)&(e.end_day<=reg.bound_day_primary)
                lost=e.terminal_category.isin(['unevaluated','censored','invalid'])&(e.loss_day<reg.bound_day_primary)
                for sid,g in e.groupby('source_id'):
                    ref=arch[(arch.step_hours==step)&(arch.field==field)&(arch.cls==cls)&(arch.source_id==sid)&(arch.region==reg.region)].iloc[0]
                    assert int(hit.loc[g.index].sum())==int(ref.n_le_bound),(step,field,cls,sid,reg.region,'arrivals')
                    assert int(lost.loc[g.index].sum())==int(ref.n_unresolved_at_bound),(step,field,cls,sid,reg.region,'unresolved')
                    controls+=1
                for cut in [60,42]:
                    for (sid,band),g in e.groupby(['source_id',f'band_{cut}']):
                        n=len(g);h=int(hit.loc[g.index].sum());u=int(lost.loc[g.index].sum())
                        rows.append(dict(step_hours=step,field=field,cls=cls,source_id=sid,cut_km=cut,band=band,region=reg.region,bound_day=int(reg.bound_day_primary),n_seeded=n,n_hit=h,n_unresolved=u,fraction=h/n,upper_unresolved=(h+u)/n,radial_min=g.radial_offset_km.min(),radial_max=g.radial_offset_km.max(),lat_min=g.lat.min(),lat_max=g.lat.max(),lon_min=g.lon.min(),lon_max=g.lon.max()))
            aus=coast&e.region.eq('AUSTRALIA')
            for sid,g in e.groupby('source_id'):
                ref=archdest[(archdest.step_hours==step)&(archdest.field==field)&(archdest.cls==cls)&(archdest.source_id==sid)].iloc[0]
                assert int(aus.loc[g.index].sum())==int(ref.n_objects)
                controls+=1
            for cut in [60,42]:
                for (sid,band),g in e.groupby(['source_id',f'band_{cut}']):
                    n=len(g);h=int(aus.loc[g.index].sum())
                    rows.append(dict(step_hours=step,field=field,cls=cls,source_id=sid,cut_km=cut,band=band,region='AUSTRALIA',bound_day=None,n_seeded=n,n_hit=h,n_unresolved=None,fraction=h/n,upper_unresolved=None,radial_min=g.radial_offset_km.min(),radial_max=g.radial_offset_km.max(),lat_min=g.lat.min(),lat_max=g.lat.max(),lon_min=g.lon.min(),lon_max=g.lon.max()))

out=pd.DataFrame(rows)
out.to_csv(ROOT/'saved_endings_by_radial_band.csv',index=False)
geom=seed.groupby(['source_id','band_60']).agg(n=('object_id','size'),lat_min=('lat','min'),lat_max=('lat','max'),lon_min=('lon','min'),lon_max=('lon','max'),radial_min=('radial_offset_km','min'),radial_max=('radial_offset_km','max')).reset_index()
geom.to_csv(ROOT/'radial_band_geometry.csv',index=False)
summary=dict(archive_comparisons_reproduced=controls,rows=len(out),primary_cut_km=60,secondary_cut_km=42,circle=dict(radius_angle_degrees=TH,center_latitude=CLA,center_longitude=CLO),reference_points=[dict(label=l,lat=a,lon=b,radial_offset_km=float(offset(a,b))) for l,a,b in [('C190',-32.97,96.33),('C191',-33.45618,95.99662)]])
(ROOT/'rebin_review_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
for sid in ['A04','A05','A06','A07','A08','A09','A10']:
    print('\nSOURCE',sid)
    for step in [6,3]:
        for band in ['inside','near','outside']:
            q=out[(out.step_hours==step)&(out.cut_km==60)&(out.source_id==sid)&(out.band==band)]
            print('step',step,band,'n',int(q.n_seeded.iloc[0]))
            for region in ['MAURITIUS','MADAGASCAR_NE','REUNION','AUSTRALIA']:
                cls='flap16' if region=='REUNION' else 'b0'
                v=q[(q.region==region)&(q.cls==cls)].set_index('field').loc[FIELDS]
                print(region,'counts',v.n_hit.tolist(),'percent',np.round(v.fraction.to_numpy()*100,2).tolist(),'unresolved',v.n_unresolved.tolist())

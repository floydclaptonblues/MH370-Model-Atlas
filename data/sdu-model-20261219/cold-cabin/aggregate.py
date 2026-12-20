import numpy as np, pandas as pd
from pathlib import Path
import json,csv
root=Path('shards'); out=Path('summaries');out.mkdir(exist_ok=True)
paths=sorted(root.glob('*.csv.gz'))
assert len(paths)==8, paths
factors=['T_end','tau_h','p_hPa','onset_utc','early_off_min','late_off_min','slow','case_K_W','electronics_W','conv_exp','design','baseline_status','curve_sign']
dr='drift_1941_to_0011_hz'; sg='oven_sag_max_K'; sp='sag_before_late_K'; ac='at_ack_vs_0011_hz'; rq='at_request_vs_0011_hz'
summary=[]; oat=[]; extrema={}; used=0
central={'T_end':-30,'tau_h':1,'p_hPa':250,'onset_utc':'17:30','early_off_min':49,'late_off_min':2,'slow':'full','case_K_W':0.5,'electronics_W':40,'conv_exp':0.5}
count_cols=['runs','thermal_solved','req_in_20','sag_gt1','sag_pre_gt1','drift_gt10','no_req_5','no_req_20','req_valid','ack_valid','ack_le_m100','ack_le_m180','ack_le_m270','ack_in_minus270_to_minus180','m180_and_drift_le10','m180_and_drift_le10_and_req_in_5']
limits=[f'{x}_{y}' for x in ['sag','sag_pre','drift','req_hz','ack_hz'] for y in ('min','max')]
rules={**{x:'sum' for x in count_cols},**{x:x.rsplit('_',1)[1] for x in limits}}
def rowdata(x):
 return {k:(None if pd.isna(v) else (v.item() if hasattr(v,'item') else v)) for k,v in x.items()}
def snip(frame):
 if not len(frame):return
 stacks=[('all',frame),('valid_baseline',frame[frame.baseline_status=='ok']),('cold_factorial',frame[frame.design=='cold_factorial'])]
 for k,d in stacks:
  if not len(d):continue
  v=d[ac].dropna()
  if v.empty:continue
  ix=v.idxmin(); rr=rowdata(frame.loc[ix])
  if k not in extrema or rr[ac]<extrema[k][ac]:extrema[k]=rr
for path in paths:
 for d in pd.read_csv(path,chunksize=200000):
  used+=len(d)
  d['curve_sign']=np.where(d.curvature_a3>=0,'positive','negative')
  snip(d)
  thermal=d[sg].notna()
  no20=thermal & (d.request_s<0)
  no5=thermal & ((d.request_s<0)|(d.request_s>300))
  drift10=d[dr].abs()>10
  d['runs']=1
  d['thermal_solved']=thermal
  d['req_in_20']=thermal & (d.request_s>=0)
  d['sag_gt1']=d[sg]>1;d['sag_pre_gt1']=d[sp]>1
  d['drift_gt10']=drift10;d['no_req_5']=no5;d['no_req_20']=no20
  d['req_valid']=d[rq].notna();d['ack_valid']=d[ac].notna()
  for n in (100,180,270):d[f'ack_le_m{n}']=d[ac]<=-n
  d['ack_in_minus270_to_minus180']=d[ac].between(-270,-180,inclusive='both')
  d['m180_and_drift_le10']=(d[ac]<=-180)&(~drift10)
  d['m180_and_drift_le10_and_req_in_5']=d['m180_and_drift_le10']&(~no5)
  for a,c in [('sag',sg),('sag_pre',sp),('drift',dr),('req_hz',rq),('ack_hz',ac)]:
   d[f'{a}_min']=d[c];d[f'{a}_max']=d[c]
  dc=sum((d[k]!=v).to_numpy(dtype=np.int8) for k,v in central.items())
  for factor,v in central.items():
   dd=d[(dc <= 1)&((dc==0)|(d[factor]!=v))]
   if len(dd):
    so=dd.groupby(factor,sort=False).agg(rules).reset_index().rename(columns={factor:'value'})
    so['value']=so.value.astype(str)
    so['factor']=factor
    oat.append(so)
  for group in [[],['island'],*[[k] for k in factors],*[['island',k] for k in factors],['baseline_status','curve_sign']]:
   if group:
    s=d.groupby(group,sort=False).agg(rules).reset_index()
    s['group']=' × '.join(group)
    s['key']=s[group].astype(str).agg(' | '.join,axis=1)
   else:
    s=pd.DataFrame([{x:(d[x].sum() if x in count_cols else getattr(d[x],rules[x])()) for x in rules}]);s['group']='all';s['key']='all'
   summary.append(s[['group','key',*rules]])
 assert used>0
 print(path,used,flush=True)
assert used==8925510,used
z=pd.concat(summary).groupby(['group','key']).agg(rules).reset_index()
for n,num,den in [('sag_gt1_pct','sag_gt1','thermal_solved'),('no_req_5_pct','no_req_5','thermal_solved'),('no_req_20_pct','no_req_20','thermal_solved'),('m180_pct','ack_le_m180','ack_valid')]:
 z[n]=100*z[num]/z[den].replace(0,np.nan)
z.to_csv(out/'by_input_and_island.csv',index=False)
if oat: pd.concat(oat).groupby(['factor','value']).agg(rules).reset_index().to_csv(out/'one_factor_central.csv',index=False)
(out/'extremes.json').write_text(json.dumps(extrema,indent=2)+'\n')
print(z[z.group.isin(['all','curve_sign','baseline_status'])].to_string(index=False))
print(json.dumps(extrema,indent=2))

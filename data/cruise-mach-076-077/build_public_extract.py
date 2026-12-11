import pandas as pd,numpy as np,sys,json,math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S,OUT=sys.argv[1],sys.argv[2]
p=pd.read_csv(S+'/m7677/pkg/PROD_SOLUTIONS.csv')
d=p[p.distinct.astype(str).str.lower().isin(['true','1'])].copy()
d['flight_id']=d.configuration+'#'+d.side+'#'+d.solution_index.astype(str)
d['mach']=d.group.str.extract(r'Mach ([0-9.]+)').astype(float)
b=pd.read_csv(S+'/stageb/mach076_077_2241_comparison.csv')[['flight_id','timing_residual_full_us','frequency_residual_centred_full_hz','timing_status']]
t=pd.read_csv(S+'/term_res/SUMMARY_BY_FLIGHT.csv')
t=t[['flight_id','responses','joint_62_us_any_treatment','latitude_at_0019_37_joint_62_min','latitude_at_0019_37_joint_62_max','longitude_at_0019_37_joint_62_min','longitude_at_0019_37_joint_62_max','height_above_model_surface_m_at_0019_37_joint_62_min','height_above_model_surface_m_at_0019_37_joint_62_max']]
m=d.merge(b,on='flight_id',how='left',validate='1:1').merge(t,on='flight_id',how='left',validate='1:1')
assert len(m)==27 and m.timing_residual_full_us.notna().all()
m['max_abs_timing_residual_three_contacts_us']=m[['timing_residual_2041_us','timing_residual_2141_us','timing_residual_0011_us']].abs().max(axis=1)
m['fuel_exhausted_before_0019_29']=m.exhaustion_minus_0019_29_s<0
out=pd.DataFrame({
 'flight':m.flight_id,'cruise_mach':m.mach,'cruise_level_pressure_altitude_ft':m.level_pressure_altitude_ft,
 'first_turn_deg':m.first_turn_deg.round(4),'second_turn_start_s_after_1941_03':m.second_turn_start_s.round(1),'second_turn_deg':m.second_turn_deg.round(4),
 'latitude_0011':m.latitude_0011.round(4),'longitude_0011':m.longitude_0011.round(4),'geometric_height_0011_m':m.geometric_height_0011_m.round(0),
 'engine_fuel_above_reserve_0011_kg':m.engine_fuel_above_reserve_0011_kg.round(1),
 'largest_timing_residual_2041_2141_0011_us':m.max_abs_timing_residual_three_contacts_us.round(2),
 'fuel_exhaustion_utc':m.fuel_exhaustion_utc,'fuel_exhaustion_minus_0019_29_s':m.exhaustion_minus_0019_29_s.round(1),
 'latitude_at_fuel_exhaustion':m.latitude_at_exhaustion.round(4),'longitude_at_fuel_exhaustion':m.longitude_at_exhaustion.round(4),
 'timing_residual_2241_us':m.timing_residual_full_us.round(2),'frequency_residual_centred_2241_hz_reported_only':m.frequency_residual_centred_full_hz.round(3),
 'terminal_responses_sampled':m.responses.fillna(0).astype(int),'terminal_responses_compatible_with_both_final_transmissions':m.joint_62_us_any_treatment.fillna(0).astype(int),
 'latitude_0019_37_min':m.latitude_at_0019_37_joint_62_min.round(4),'latitude_0019_37_max':m.latitude_at_0019_37_joint_62_max.round(4),
 'longitude_0019_37_min':m.longitude_at_0019_37_joint_62_min.round(4),'longitude_0019_37_max':m.longitude_at_0019_37_joint_62_max.round(4),
 'height_0019_37_m_min':m.height_above_model_surface_m_at_0019_37_joint_62_min.round(0),'height_0019_37_m_max':m.height_above_model_surface_m_at_0019_37_joint_62_max.round(0)})
out=out.sort_values(['cruise_level_pressure_altitude_ft','cruise_mach','flight']).reset_index(drop=True)
out.to_csv(OUT+'/flights_27.csv',index=False)
g=out.groupby(['cruise_mach','cruise_level_pressure_altitude_ft'])
print(g.agg(n=('flight','size'),lat0=('latitude_0011','min'),lat1=('latitude_0011','max'),lon0=('longitude_0011','min'),lon1=('longitude_0011','max'),f0=('engine_fuel_above_reserve_0011_kg','min'),f1=('engine_fuel_above_reserve_0011_kg','max'),e0=('fuel_exhaustion_utc','min'),e1=('fuel_exhaustion_utc','max'),r0=('timing_residual_2241_us','min'),r1=('timing_residual_2241_us','max'),fr0=('frequency_residual_centred_2241_hz_reported_only','min'),fr1=('frequency_residual_centred_2241_hz_reported_only','max'),mx=('largest_timing_residual_2041_2141_0011_us','max'),comp=('terminal_responses_compatible_with_both_final_transmissions','sum'),resp=('terminal_responses_sampled','sum'),h=('geometric_height_0011_m','median')).to_string())
e=out[out.terminal_responses_sampled>0];print('fuel-end pos',e.latitude_at_fuel_exhaustion.min(),e.latitude_at_fuel_exhaustion.max(),e.longitude_at_fuel_exhaustion.min(),e.longitude_at_fuel_exhaustion.max(),'| 0019:37',e.latitude_0019_37_min.min(),e.latitude_0019_37_max.max(),e.longitude_0019_37_min.min(),e.longitude_0019_37_max.max(),e.height_0019_37_m_min.min(),e.height_0019_37_m_max.max())
# figure
c=json.load(open('data/cruise-production-108/catalogue.json'))
F=pd.DataFrame([{'mach':f['mach'],'lev':f['levelFt'],'lat':f['position0011']['latitude'],'lon':f['position0011']['longitude']} for f in c['flights']])
la0,lo0,ang=0.5345,64.4641,44.4701
def ring():
    pts=[]
    for brg in np.arange(100,150,0.05):
        p1=math.radians(la0);l1=math.radians(lo0);b=math.radians(brg);a=math.radians(ang)
        p2=math.asin(math.sin(p1)*math.cos(a)+math.cos(p1)*math.sin(a)*math.cos(b));l2=l1+math.atan2(math.sin(b)*math.sin(a)*math.cos(p1),math.cos(a)-math.sin(p1)*math.sin(p2))
        pts.append((math.degrees(l2),math.degrees(p2)))
    return np.array(pts)
R=ring()
fig,ax=plt.subplots(figsize=(9.6,7.2),dpi=200)
ink='#1f2933';mut='#6b7785'
ax.plot(R[:,0],R[:,1],color=ink,lw=1.2,zorder=2);
old=[(0.75,'#8a94a3','o','Mach 0.75 (original catalogue)'),(0.78,'#4b5563','s','Mach 0.78 (original catalogue)')]
for mm,col,mk,lab in old:
    x=F[(F.mach==mm)&(F.lat<-33)];ax.scatter(x.lon,x.lat,s=26,marker=mk,facecolor='none',edgecolor=col,lw=1.1,label=lab,zorder=3)
new=[((0.76,33985),'#0072B2','^','Mach 0.76 at 33,985 ft'),((0.76,31946),'#D55E00','D','Mach 0.76 at 31,946 ft'),((0.77,33985),'#009E73','v','Mach 0.77 at 33,985 ft')]
for (mm,lv),col,mk,lab in new:
    x=out[(out.cruise_mach==mm)&(out.cruise_level_pressure_altitude_ft==lv)];ax.scatter(x.longitude_0011,x.latitude_0011,s=46,marker=mk,color=col,edgecolor='white',lw=0.6,label=lab,zorder=5)
ax.scatter((e.longitude_0019_37_min+e.longitude_0019_37_max)/2,(e.latitude_0019_37_min+e.latitude_0019_37_max)/2,s=70,marker='*',color='#D55E00',edgecolor=ink,lw=0.5,zorder=6,label='Mach 0.76 at 31,946 ft: airborne at 00:19:37')
ax.set_xlim(89.6,93.6);ax.set_ylim(-37.0,-33.6);ax.set_aspect(1/math.cos(math.radians(35.3)))
ax.set_xlabel('Longitude (°E)',color=ink);ax.set_ylabel('Latitude (°)',color=ink)
ax.grid(color='#e3e7ec',lw=0.6);ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_color('#c5ccd6')
ax.tick_params(colors=mut,labelsize=9)
i=np.argmin(abs(R[:,1]+35.45));ax.annotate('7th arc (00:19:29 UTC), sea level',xy=(R[i,0],R[i,1]),xytext=(6,-34),textcoords='offset points',fontsize=9,color=ink,rotation=38)
ax.legend(loc='upper left',fontsize=8.5,frameon=True,facecolor='white',edgecolor='#c5ccd6',title='Saved airborne positions at 00:11 UTC',title_fontsize=9)
ax.set_title('Cruise flights at Mach 0.76 and 0.77 beside the original catalogue',fontsize=12,color=ink,loc='left',pad=10)
fig.text(0.012,0.012,'Conditional model positions of an airborne aircraft, not impact positions. Marker density reflects how the runs were sampled, not likelihood.',fontsize=8,color=mut)
fig.tight_layout(rect=(0,0.03,1,1));fig.savefig(OUT+'/positions_0011.png',facecolor='white')

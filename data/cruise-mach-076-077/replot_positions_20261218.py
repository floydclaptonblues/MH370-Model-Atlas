"""Redraw positions_0011.png with the 7th arc from the Atlas timing-arc file (engine geometry, 40,000 ft line).
18 December 2026: the original figure drew a circle of 44.4701 deg about 0.5345 N, 64.4641 E, which lies 8.5-13.5 km beyond the arc
(see archive.html#arc7-circle). Everything else is unchanged; inputs are the public flights_27.csv and the cruise-production catalogue.
Run from the repository root: python3 data/cruise-mach-076-077/replot_positions_20261218.py"""
import pandas as pd,numpy as np,json,math,os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));os.chdir(ROOT)
OUT='data/cruise-mach-076-077'
out=pd.read_csv(OUT+'/flights_27.csv');e=out[out.terminal_responses_sampled>0]
e=e.rename(columns={})
# figure
c=json.load(open('data/cruise-production-108/catalogue.json'))
F=pd.DataFrame([{'mach':f['mach'],'lev':f['levelFt'],'lat':f['position0011']['latitude'],'lon':f['position0011']['longitude']} for f in c['flights']])
def ring():
    t=pd.read_csv(os.path.join(ROOT,'data','timing-arcs','MH370_timing_arcs.csv'))
    g=t[(t.line_id=='A7_001929_40000ft')&(t.latitude_deg<-20)&(t.longitude_deg.between(80,110))].sort_values('longitude_deg')
    return g[['longitude_deg','latitude_deg']].to_numpy()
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
i=np.argmin(abs(R[:,1]+35.45));ax.annotate('7th arc (00:19:29 UTC), 40,000 ft',xy=(R[i,0],R[i,1]),xytext=(6,-34),textcoords='offset points',fontsize=9,color=ink,rotation=38)
ax.legend(loc='upper left',fontsize=8.5,frameon=True,facecolor='white',edgecolor='#c5ccd6',title='Saved airborne positions at 00:11 UTC',title_fontsize=9)
ax.set_title('Cruise flights at Mach 0.76 and 0.77 beside the original catalogue',fontsize=12,color=ink,loc='left',pad=10)
fig.text(0.012,0.012,'Conditional model positions of an airborne aircraft, not impact positions. Marker density reflects how the runs were sampled, not likelihood.',fontsize=8,color=mut)
fig.tight_layout(rect=(0,0.03,1,1));fig.savefig(OUT+'/positions_0011.png',facecolor='white')

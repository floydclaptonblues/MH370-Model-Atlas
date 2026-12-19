import json,numpy as np
A=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),'')
r=json.load(open(A+'rings.json'));g=[x for x in r['rings'] if x['t'].startswith('2014-03-08T00:19:29')][0]
CLAT,CLON=g['clat'],g['clon'];TH=np.array(g['th']);BR=np.arange(0,360.25,0.5)
k=np.pi/180;Rk=6371.0
def dest(la,lo,b,th):
    p,l,bb,a=la*k,lo*k,b*k,th*k;p2=np.arcsin(np.sin(p)*np.cos(a)+np.cos(p)*np.sin(a)*np.cos(bb));return p2/k,(l+np.arctan2(np.sin(bb)*np.sin(a)*np.cos(p),np.cos(a)-np.sin(p)*np.sin(p2)))/k
def ang(la1,lo1,la2,lo2):
    a,b,c,d=la1*k,lo1*k,la2*k,lo2*k;return np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(b-d),-1,1))/k
def brg(la1,lo1,la2,lo2):
    a,b,c,d=la1*k,lo1*k,la2*k,lo2*k;return (np.arctan2(np.sin(d-b)*np.cos(c),np.cos(a)*np.sin(c)-np.sin(a)*np.cos(c)*np.cos(d-b))/k)%360
LLA,LLO=dest(CLAT,CLON,BR,TH)   # corrected 40,000 ft line (engine geometry), as drawn from rings.json
def new_signed_km(la,lo):
    """signed radial surface distance (6,371 km sphere), positive = beyond (farther from the satellite) the corrected 40,000 ft line"""
    b=brg(CLAT,CLON,la,lo);return (ang(CLAT,CLON,la,lo)-np.interp(b,BR,TH))*k*Rk
def old_signed_km(la,lo): return (ang(0.5345,64.4641,la,lo)-44.4701)*k*Rk

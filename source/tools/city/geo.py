"""lon/lat -> project feet (same fit as make.py)"""
import math,numpy as np
TH,SX,SY,SC=math.radians(30.537),-34.6,72.4,1.0231; LAT0,LON0=40.7118,-74.0131; a_=6378137.; e2=(1/298.257223563)*(2-1/298.257223563); s_=math.sin(math.radians(LAT0)); KY=math.radians(1)*a_*(1-e2)/(1-e2*s_*s_)**1.5/.3048; KX=math.radians(1)*a_/math.sqrt(1-e2*s_*s_)*math.cos(math.radians(LAT0))/.3048; C,Sn=math.cos(TH),math.sin(TH)
def proj(ll): ll=np.asarray(ll,float); x=(ll[...,0]-LON0)*KX; y=(ll[...,1]-LAT0)*KY; X=C*x-Sn*y+SX/SC; Y=Sn*x+C*y+SY/SC; r=np.hypot(X,Y); k=1+.0231*np.minimum(1,1200/np.maximum(r,1)); return np.stack([X*k,Y*k],-1)

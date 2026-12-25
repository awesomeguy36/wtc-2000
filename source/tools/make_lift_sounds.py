"""Own synthesised elevator sounds: click, bell, doors, travel."""
import numpy as np,wave,os
R=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); SR=44100; g=np.random.default_rng(3)
def low(x,f):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(q/f)**4),len(x))
def save(n,x,p):
    x=np.concatenate([x,np.zeros(2000)]); x=x/np.abs(x).max()*p; d=(x*32767).astype("<i2").tobytes()
    for o in (R+"/unreal/WTCRebuild/Content/Data/snd/",R+"/web/public/snd/"):
        w=wave.open(o+n+".wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d); w.close()
t=np.arange(int(SR*.09))/SR; save("lift_click",np.sin(2*np.pi*1900*t)*np.exp(-t*90)+.5*low(g.normal(size=len(t)),3000)*np.exp(-t*140),.35)
t=np.arange(int(SR*1.7))/SR; save("lift_ding",sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in ((1318.5,1,2.6),(2637,.35,4),(3960,.16,6),(1322,.4,2.4))),.45)
n=int(SR*1.9); t=np.arange(n)/SR; e=np.clip(t/.15,0,1)*np.clip((1.85-t)/.25,0,1); x=low(g.normal(size=n),420)*e+.22*np.sin(2*np.pi*(62+9*np.sin(t*2))*t)*e; k=int(SR*1.72); m=int(SR*.12); x[k:k+m]+=low(g.normal(size=m),700)*np.exp(-np.arange(m)/SR*38)*2.2; save("lift_door",x,.4)
n=int(SR*10.5); t=np.arange(n)/SR; e=np.clip(t/1.4,0,1)*np.clip((10.4-t)/2.2,0,1); save("lift_run",e*(low(g.normal(size=n),260)*(1+.2*np.sin(t*3.1))+.10*np.sin(2*np.pi*118*t)+.06*np.sin(2*np.pi*236.5*t)+.35*low(g.normal(size=n),1400)*.25),.34); print("ok")

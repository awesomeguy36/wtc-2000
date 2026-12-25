"""Winter versions of the plaza lamp banners: own artwork, drawn by code."""
import math,os
from PIL import Image,ImageDraw,ImageFont
R=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
def make(n,bg,fg,words):
    k=2; W,H=512*k,1372*k; im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im); cx,cy=W/2,H*.37
    def ln(a,b,w): d.line([a,b],fill=fg,width=w); [d.ellipse([p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2],fill=fg) for p in (a,b)]
    for i in range(6):
        a=math.radians(60*i+30); u=(math.cos(a),math.sin(a)); L=205*k; ln((cx,cy),(cx+u[0]*L,cy+u[1]*L),15*k)
        for t,s in ((.42,62),(.66,52),(.86,30)):
            for q in (-1,1): b=a+q*math.radians(52); p=(cx+u[0]*L*t,cy+u[1]*L*t); ln(p,(p[0]+math.cos(b)*s*k,p[1]+math.sin(b)*s*k),11*k)
    y=H*.76
    for w in words:
        f=ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf",66*k); ww=d.textlength(w,font=f)
        if ww>W*.86: f=ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf",int(66*k*W*.86/ww)); ww=d.textlength(w,font=f)
        d.text(((W-ww)/2,y),w,font=f,fill=(248,246,238)); y+=84*k
    im=im.resize((512,1024),Image.LANCZOS); im.save(f"{R}/textures/T_{n}.png"); im.save(f"{R}/web/public/tex/{n}.webp",quality=90)
make("BannerXA",(150,18,24),(246,240,224),["SEASON'S","GREETINGS"]); make("BannerXB",(16,72,48),(226,190,96),["WINTER","ON THE PLAZA"])

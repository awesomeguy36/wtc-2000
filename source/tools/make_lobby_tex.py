"""Original artwork for the lobbies: festival banners, a woven wall piece, the directory board. Abstract shapes drawn by code; nothing copied from the real works, which were by other artists."""
import math,random,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
R=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); F="C:/Windows/Fonts/"
def font(n,s): return ImageFont.truetype(F+n,s)
def save(im,n):
    im=im.convert("RGB"); im.save(f"{R}/textures/T_{n}.png"); im.save(f"{R}/web/public/tex/{n}.webp",quality=88); print(n,im.size)
def swirl(d,rnd,cx,cy,sc,col,w):                               # a leaping figure made of three ribbons
    for k in range(5):
        a0=rnd.uniform(0,6.28); pts=[]
        for i in range(40): t=i/39; a=a0+t*rnd.choice([2.2,-2.2,1.5]) ; r=sc*(.15+t*.9); pts.append((cx+r*math.cos(a)*.7+sc*.12*math.sin(5*t+k),cy+r*math.sin(a)))
        for i,(p,q) in enumerate(zip(pts,pts[1:])): ww=int(w*(1-abs(i/39-.45)*1.6))+2; d.line([p,q],fill=col,width=ww); d.ellipse([q[0]-ww/2,q[1]-ww/2,q[0]+ww/2,q[1]+ww/2],fill=col)
    d.ellipse([cx-w*.8,cy-sc*.62-w*.8,cx+w*.8,cy-sc*.62+w*.8],fill=col)
def banner(n,bg,fg,ac,seed,words):
    rnd=random.Random(seed); W,H=512,1536; im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im)
    for i in range(26): y=rnd.uniform(0,H); d.line([(0,y),(W,y+rnd.uniform(-160,160))],fill=tuple(int(a+(b-a)*rnd.uniform(.08,.35)) for a,b in zip(bg,ac)),width=rnd.randint(8,46))
    im=im.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(im); swirl(d,rnd,W*.52,H*.56,300,ac,64); swirl(d,rnd,W*.46,H*.60,240,fg,44)
    f=font("seguisb.ttf",92); y=70
    for w in words: d.text((36,y),w,font=f,fill=fg); y+=96
    d.text((36,H-92),"World Trade Center Plaza",font=font("segoeui.ttf",32),fill=fg); d.text((36,H-52),"Dance, music and song",font=font("segoeui.ttf",26),fill=fg)
    a=np.asarray(im).astype(float); a*=1+(np.random.default_rng(seed).random((H,W,1))-.5)*.06; save(Image.fromarray(a.clip(0,255).astype("uint8")),n)
banner("LobbyBannerA",(20,52,120),(245,205,60),(20,140,190),4,["evening","stars"]); banner("LobbyBannerB",(214,82,20),(250,226,150),(40,60,140),9,["evening","stars"]); banner("LobbyBannerC",(236,150,24),(24,40,110),(200,50,30),15,["on","stage"]); banner("LobbyBannerD",(60,30,110),(240,120,40),(30,120,190),22,["evening","stars"])
# woven piece: heavy wool in earth colours
rnd=random.Random(5); W,H=1344,768; im=Image.new("RGB",(W,H),(196,176,140)); d=ImageDraw.Draw(im)
for c,pts in (((28,26,30),[(80,140),(420,60),(560,300),(300,420),(120,360)]),((160,40,30),[(620,90),(980,40),(1090,250),(820,330),(640,260)]),((30,66,120),[(980,420),(1260,330),(1290,640),(1040,700)]),((206,150,36),[(180,500),(470,460),(520,700),(230,720)]),((44,96,66),[(640,430),(860,400),(900,640),(700,690)])):
    s=[]
    for i in range(len(pts)):
        p,q=pts[i],pts[(i+1)%len(pts)]
        for k in range(20): t=k/20; s.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    for _ in range(60): s=[((s[i-1][0]+s[i][0]*2+s[(i+1)%len(s)][0])/4,(s[i-1][1]+s[i][1]*2+s[(i+1)%len(s)][1])/4) for i in range(len(s))]
    d.polygon(s,fill=c); d.line(s+[s[0]],fill=(20,18,18),width=11)
for _ in range(9): x,y=rnd.uniform(60,W-60),rnd.uniform(60,H-60); r=rnd.uniform(10,28); d.ellipse([x-r,y-r,x+r,y+r],fill=rnd.choice([(20,18,18),(160,40,30),(230,214,180)]))
a=np.asarray(im).astype(float); yy,xx=np.mgrid[0:H,0:W]; a*=(.82+.10*np.sin(xx*1.57)*np.sin(yy*.9)+.08*np.random.default_rng(1).random((H,W)))[...,None]; save(Image.fromarray(a.clip(0,255).astype("uint8")),"WovenPiece")
# directory board: floors and uses as published, no tenant names
def board(n,tower,rows):
    im=Image.new("RGB",(768,1024),(16,17,19)); d=ImageDraw.Draw(im); d.rectangle([0,0,768,120],fill=(30,30,33)); d.text((40,26),tower,font=font("seguisb.ttf",54),fill=(240,238,230)); y=160
    for a,b in rows: d.text((40,y),a,font=font("seguisb.ttf",34),fill=(240,205,120)); d.text((250,y),b,font=font("segoeui.ttf",34),fill=(236,234,226)); y+=66
    save(im,n)
board("Directory1","1 World Trade Center",[("107","Windows on the World"),("106","Banquet rooms"),("79 to 105","Offices"),("78","Sky lobby"),("45 to 77","Offices"),("44","Sky lobby"),("43","Cafeteria"),("9 to 40","Offices"),("Plaza","Mezzanine, plaza doors"),("Lobby","West Street, Concourse"),("","Visitors: please register at the desk")])
board("Directory2","2 World Trade Center",[("Roof","Outdoor deck"),("107","Top of the World"),("79 to 106","Offices"),("78","Sky lobby"),("45 to 77","Offices"),("44","Sky lobby"),("43","Tenant cafeteria"),("9 to 40","Offices"),("Plaza","Mezzanine, plaza doors"),("Lobby","Liberty Street, Concourse"),("","Visitors: please register at the desk")])

"""Views of the upper floors in the tower frame -> Unreal route csv (cm) and tmp/upviews.json for the browser (metres)."""
import sys,os,json; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R); import layout as L
V=[ # name, tower, floor, x, y, eye above slab, yaw, pitch, hour
("dine_n",1,107,-20,90,5.5,20,0,11),("dine_tier",1,107,-30,52,9.6,60,-6,11),("bar",1,107,12,-56,7.6,-35,3,17.6),("bar_window",1,107,80,-86,7.6,-50,-2,20.5),("reception",1,107,-90,-14,7.6,5,0,11),("wildblue",1,107,-32,-64,7.6,200,-2,20.5),
("banquet",1,106,-90,50,5.5,20,-3,11),("office100",1,100,-78,46,5.5,35,-4,11),("private96",1,96,-70,80,5.5,20,-3,11),("trading97",2,97,-86,48,5.5,25,-4,11),("office_night",1,100,60.0,93,5.5,65,-6,20.5),
("deck_food",2,107,-66,-92,7.6,35,-2,11),("deck_window",2,107,10,-95,7.6,-60,-10,11),("deck_model",2,107,-14,64,7.8,150,-14,11),("deck_shop",2,107,-20,56,7.6,195,0,11),("deck_theatre",2,107,-96,-30,7.6,50,2,11),("deck_escalator",2,107,74,51,7.6,180,14,11),
("roof_ring",2,"roof",-60,-78,5.5,0,-4,11),("roof_nyc",2,"roof",79,-40,5.5,20,-8,11),("roof_hut",2,"roof",62,76,5.5,240,2,11),("roof_t1",2,"roof",-20,80,5.5,75,-3,17.6),("roof_night",2,"roof",80,10,5.5,10,-10,20.5)]
o=[];w=[]
for n,t,f,x,y,z,a,p,h in V:
    X,Y=L.up(t,x,y); Z=(L.DECK_TOP if f=="roof" else L.FL[f])+z; a+=90*(t-1); X,Y,Z=X*L.FT,Y*L.FT,Z*L.FT
    o.append(f"{n},fly,{X*100:.0f},{-Y*100:.0f},{Z*100-77:.0f},{p},{-a},{h}"); w.append([n,round(X,2),round(Y,2),round(Z-1.65,2),a,p,h])
open(R+"/unreal/scripts/tour_up.csv","w").write("\n".join(o)); json.dump(w,open(R+"/web/public/upviews.json","w"))

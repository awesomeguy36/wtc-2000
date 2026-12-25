"""Walking and lift tests of the upper floors -> tour_upw.csv / tour_upl.csv for Unreal and upwalks.json for the browser. Tower frame, feet; z above the slab. want = (least metres, most metres, dz metres or None)."""
import sys,os,json; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R); import layout as L
ZT=L.DECK_TOP-L.FL[107]; ZL=37.2
W=[("w96_hall",1,96,-27.5,-5,0,90,(3,99,0)),("w96_office",1,96,6.2,78,0,90,(3.2,9,0)),("w100_hall",1,100,-27.5,-5,0,90,(3,99,0)),("w100_aisle",1,100,0,52,0,90,(12,17,0)),("w106_hall",1,106,27,-6.6,0,90,(3,99,0)),("w107_hall",1,107,-14,-16,2,180,(3,99,0)),
("dine_down",1,107,2,38,2,90,(16,20,-.61)),("dine_up",1,107,2,98,0,-90,(15,20,None)),("dine_east",1,107,79,36,2,0,(4,8,-.61)),("bar_in",1,107,0,-40,2,-90,(14,20,0)),("wild_in",1,107,-10,-63,2,180,(5,20,0)),
("w97_hall",2,97,-27.5,-5,0,90,(3,99,0)),("w97_aisle",2,97,0,48,0,90,(13,18,0)),("deck_hall",2,107,27,-6.6,2,90,(3,99,0)),("deck_step_down",2,107,0,-91,2,-90,(2,4,-.61)),("deck_step_up",2,107,0,-100,0,90,(6,20,.61)),("deck_rail",2,107,16,-91,2,-90,(0,2.2,0)),
("esc1",2,107,66,51,2,180,(9,19,None)),("esc1b",2,107,34,51,2+35.2*26/61+.6,180,(9,14,None)),("esc2",2,107,-6,59,ZL,0,(9,19,None)),("esc2b",2,107,30,59,ZL+(ZT-ZL)*31/61+.6,0,(9,14,None)),("esc_out",2,107,62,58,ZT,90,(6,8.5,0)),
("roof_ring",2,"roof",-60,-78,0,0,(14,19,0)),("roof_ring2",2,"roof",78,-78,0,90,(14,19,0)),("roof_rail",2,"roof",7,-78,0,-90,(0,2.2,0)),("roof_in",2,"roof",62,76,0,-90,(4,6.5,0)),("deck_shop",2,107,-20,50.75,2,180,(6,19,0)),("deck_food",2,107,-66,-56,2,0,(10,19,0))]
o=[];j=[]
for n,t,f,x,y,z,a,w in W:
    X,Y=L.up(t,x,y); Z=(L.DECK_TOP if f=="roof" else L.FL[f])+z; a+=90*(t-1); X,Y,Z=X*L.FT,Y*L.FT,Z*L.FT; o.append(f"{n},walk,{X*100:.0f},{-Y*100:.0f},{Z*100+94:.0f},0,{-a},11"); j.append(dict(n=n,p=[X,Y,Z],a=a,w=w))
S=unique=[]; q=[]
for T in L.lifts():
    P=T["stops"]
    for i in range(1,len(P)): S.append((f"L{T['name'][0]}_0to{i}",P[0]["p"],i)); S.append((f"L{T['name'][0]}_{i}to0",P[i]["p"],0))
for n,p,i in S: q.append(f"{n},lift,{p[0]*100:.0f},{-p[1]*100:.0f},{p[2]*100+92:.0f},0,0,{i}")
open(R+"/unreal/scripts/tour_upw.csv","w").write("\n".join(o+q)); json.dump(dict(walks=j,lifts=L.lifts()),open(R+"/web/public/upwalks.json","w")); print(len(o),len(q))

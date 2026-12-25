"""Steered walks through the hotel for the browser test: street door, lobby, curved stair up, corridor to 1 WTC, ballroom, desk, bar -> web/public/hotelwalks.json (metres, project frame)"""
import sys,math,json; sys.path.insert(0,"."); import layout as L
W0,W1=L.WTC3[5],L.WTC3[4]; hl=math.dist(W0,W1); hu=((W1[0]-W0[0])/hl,(W1[1]-W0[1])/hl); hn=(-hu[1],hu[0]); HYB=math.degrees(math.atan2(-hu[1],hu[0]))
hw=lambda s,t:(W0[0]+hu[0]*(s+L.HOTEL_IN)+hn[0]*t,W0[1]+hu[1]*(s+L.HOTEL_IN)+hn[1]*t)
def Q(px,py): X=(px-400)/3.118+L.T1[0]; Y=L.T1[1]-L.T_REF/2-(py-67)/3.118; d=(X-W0[0],Y-W0[1]); return (d[0]*hu[0]+d[1]*hu[1]-L.HOTEL_IN,d[0]*hn[0]+d[1]*hn[1])
CS,CT=Q(282.3,648.3); cp=lambda r,a:(CS+r*math.cos(math.radians(a)),CT+r*math.sin(math.radians(a))); R=13.9; TA,TB=98+HYB,293+HYB
stair=[cp(R,TB+9)]+[cp(R,TB-(TB-TA)*i/24) for i in range(25)]
W={"street_to_lobby":([(78.2,-16),(78.2,4),(78.2,16)],None,0),"stair_up":(stair,0,22),"stair_down":(stair[::-1],22,0),"corridor_to_1WTC":([Q(373,425),Q(373,300),Q(373,170),Q(373,142),Q(387,120),Q(387,48),Q(387,20)],0,0),"to_ballroom":([Q(385,373),Q(412,373),Q(431,400),Q(431,441),Q(431,470)],0,0),"lobby_to_desk":([(90,22),(110,24),(138,16),(146,20)],0,0)}
J={k:dict(path=[[round(v*.3048,3) for v in hw(*p)] for p in P],z0=None if z0 is None else round(z0*.3048,3),z1=round(z1*.3048,3)) for k,(P,z0,z1) in W.items()}
json.dump(J,open("web/public/hotelwalks.json","w")); print({k:(v["path"][0],v["path"][-1]) for k,v in J.items()})
# the Windows version walks straight pieces of the same routes: unreal/scripts/tour_ha.csv

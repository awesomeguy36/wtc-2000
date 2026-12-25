"""Writes the automated test routes. usage: make_tour.py <layout dir> <out dir>. Feet (east, north, height above concourse); yaw: 0 east, 90 south, 180 west, -90 north."""
import sys; sys.path.insert(0, sys.argv[1]); import layout as L
F=30.48; P=L.PLAZA; e=2.95
V=[("01_start","view",330,60,P,16,192),("02_fountain","view",300,60,P,6,228),("03_wtc1_base","view",70,110,P,14,195),("04_look_up","view",25,150,P,62,180),
("05_wtc2","view",130,-20,P,30,90),("06_wtc5","view",190,235,P,14,-40),("07_wtc7_bridge","view",-10,480,P,20,-100),("08_west_st","view",-330,20,.5,22,-20),("09_church","view",640,80,18.5,18,180),
("10_mezzanine","view",-14,150,P,5,180),("12_lobby_floor","view",-205,250,0,16,20),("13_lobby_void","view",-30,262,P,-2,165),("14_lobby2_street","view",30,-250,0,16,-50),("11_aerial","fly",1100,-1000,700,-14,222),
("20_panels","view",-4,176,P,6,196),("21_paving","view",300,120,P,-32,200),("22_fountain_ring","view",268,212,P,-6,140),("23_south_street","view",90,-372,-.5,16,-75),("24_door","view",6,132,P,3,190),("25_skin_high","fly",16,190,420,4,205),
("w1_plaza","walk",430,110,P,0,180),("w2_tower_column","walk",20,199.4,P,0,180),("w3_wtc5_wall","walk",420,150,P,0,-90),("w4_church_stairs_down","walk",552,100,P,0,0),("w5_church_stairs_up","walk",568,100,19,0,180),("w7_escalator_up","walk",-36.5,161,0,0,-90),("w8_street_door","walk",-236,174.4,-.5,0,0),("w9_street_door2","walk",119,-292,0,0,-90),("w6_into_lobby","walk",10,174.4,P,0,180),
("w10_ring_steps","walk",*[round(L.FOUNTAIN[i]+75*c,1) for i,c in ((0,.0785),(1,-.9969))],P,0,-90),("w11_basin_wall","walk",*[round(L.FOUNTAIN[i]+56*c,1) for i,c in ((0,.0785),(1,-.9969))],P-1.4,0,-90)]
def write(name,sel):
    q=[v for v in V if sel(v)]
    with open(sys.argv[2]+"/"+name,"w") as f:
        for n,m,x,y,z,pt,yw in q: f.write(f"{n},{m},{x*F:.0f},{-y*F:.0f},{(z+e)*F+(4 if m!='fly' else 0):.0f},{pt},{yw}\n")
    print(name,len(q))
write("tour.csv",lambda v:True); write("tour_views.csv",lambda v:v[1]!="walk"); write("tour_walk.csv",lambda v:v[1]=="walk")
key=("01","02","03","20","21","22","05","06","24","13"); write("tour_key.csv",lambda v:v[0][:2] in key)

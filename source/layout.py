"""Single source of truth for the WTC model. Units: FEET. x = project east, y = project north (tower grid,
about 29 deg clockwise of true north), z = 0 at Port Authority elevation 310 ft (Concourse / West St lobby level).
Origin = midpoint between tower centres. Confidence: A drawing/government text, B traced (+-8 ft), C estimate."""
FT = 0.3048
MAP_S, MAP_X0, MAP_Y0 = 2.70, 527.25, 552.75           # FEMA 403 Fig 1-1 embedded image, ft per px
def m(px, py): return ((px-MAP_X0)*MAP_S, -(py-MAP_Y0)*MAP_S)
def a(px, py): return ((px-700)*.765-10, -(py-672)*.765+65.5)   # rotated aerial (FEMA Fig 1-9A)

# ---- Towers (A: NCSTAR 1-1 Figs 2-2, 2-3, 2-8, 2-9)
T_REF = 207+2/12; T_CHAMFER = 6+11/12; COL_N = 59; COL_SP = 3+4/12; BASE_SP = 10.0; BASE_N = 19
T1, T2 = m(485, 490), m(569.5, 615.5)                   # B
SPANDREL = 52/12; SPANDREL_TOP = 1.125                  # spandrel top above floor line
CLAD_W, WINDOW_W = 22/12, 18/12                         # B: measured on photo S9 (cover 21.4 in, gap 18.6 in of the 40 in pitch); v0.2 had them swapped
PLAZA = 22.0                                            # A-: scaled/labelled from Figs 2-2, 2-3 (EL 332)
def floors():
    z = {1: 0.0, 9: 104.0}
    def run(f0, f1, h):
        for f in range(f0, f1): z[f+1] = z[f]+h
    z[7] = 418+11.5/12-310-(3+10/12+6.5+17+5.5/12)-1-2/12; z[8] = (z[7]+z[9])/2
    run(9, 40, 12); run(40, 45, 14); run(45, 67, 12); run(67, 68, 16); run(68, 74, 12)
    run(74, 77, 14); run(77, 78, 12); run(78, 79, 14); run(79, 106, 12)
    z[107] = z[106]+14.5; z[108] = z[107]+17.5; z[109] = z[108]+14; z[110] = z[109]+11+8/12      # A: section drawing A-A-180 (1967, revised to 1975)
    z["roof"] = 1368.0
    return z
FL = floors(); ROOF1 = 1368.0; ROOF2 = 1362.0; ANTENNA = 360.0
MECH = {7, 8, 41, 42, 75, 76, 108, 109}                 # louvred floors, Fig 2-2
TREE = dict(col_top=372+4/12-310, spread_top=383+8/12-310, col_w=3.0)  # A except col_w (C: cladding width)

# ---- Upper floors (v0.7). Tower frame: x along the long side of the core, as drawn for 1 WTC; 2 WTC is the same plan turned 90 deg (NCSTAR 1-1)
RAISED = 2.0                                            # floor 107: walking level at the core above the slab (A, A-A-180)
DECK_TOP = 1377.0                                       # published height of the outdoor platform of 2 WTC
def up(t, x, y): return (T1[0]+x, T1[1]+y) if t == 1 else (T2[0]-y, T2[1]+x)
def lifts():                                            # where a lift can be called, and where it goes: name, x, y, z, facing (tower frame)
    ex = [(-65.5+(k+.5)*131/12, s*50) for k in range(12) for s in (1, -1)]
    st = {1: [("Lobby, street level", 5.5, 52, 0, 90), ("Floor 96, private offices", -27.5, -5, FL[96], 90), ("Floor 100, open-plan offices", -27.5, -5, FL[100], 90), ("Floor 106, banquet rooms", 27, -6.6, FL[106], 90), ("Floor 107, Windows on the World", -14, -16, FL[107]+RAISED, 180)],
          2: [("Lobby, street level", 5.5, 52, 0, 90), ("Floor 97, trading floor", -27.5, -5, FL[97], 90), ("Floor 107, Top of the World", 27, -6.6, FL[107]+RAISED, 90), ("Rooftop observation deck", 62, 69, DECK_TOP, 90)]}
    r = []
    for t in (1, 2):
        w = lambda x, y, z: [round(v*FT, 3) for v in (*up(t, x, y), z)]; tn = 90*(t-1)
        r.append(dict(name=f"{t} World Trade Center", spots=[w(x, y, 0) for x, y in ex]+[w(*q[1:4]) for q in st[t][1:]]+([w(62, 57, DECK_TOP)] if t == 2 else []), stops=[dict(n=q[0], p=w(*q[1:4]), yaw=q[4]+tn) for q in st[t]]))
    return r

# ---- Low buildings
def _w5():
    x0, y0 = m(570, 364)
    return [(x0+x, y0-y) for x, y in [(0,0),(229,0),(229,30),(420,30),(420,183),(391,183),(391,330),(237,330),(237,197),(183,197),(183,212),(0,212)]]
WTC5 = _w5()                                            # A- shape: FEMA Fig 4-1 (330 x 420 ft)
WTC6 = [m(*p) for p in [(393,356),(479,356),(479,366),(547,366),(547,420),(492,420),(492,440),(426,440),(426,410),(393,410)]]
WTC4 = [m(*p) for p in [(620,596),(663,596),(663,539),(717,539),(717,596),(742,596),(742,650),(686,650),(686,662),(620,662)]]
# Hotel. Shape: structural plan FEMA 403 Fig 3-4, scaled on its 26 ft bays (rms under 1 ft). Place: overhead photo Fig 1-9A corrected for lean gives the north-west corner at (-179, 40) and the south-west at (-109, -307);
# site map Fig 1-1 gives (-173, 37) for the first. Both agree with the plan's own 342 ft north to south, so A- shape, B place (+-6 ft).
HOTEL_NW = (-180.0, 39.0)
WTC3 = [(HOTEL_NW[0]+x, HOTEL_NW[1]+y) for x, y in [(0,0), (63.3,0), (63.3,-112.4), (133.3,-342), (68.3,-342), (0,-122.1)]]   # NW, NE, east bend, SE, SW, west bend
HOTEL_IN = 9.0                                          # the walkable rooms start this far along the slanted front
HOTEL_TABLES = [(57,72), (57,84), (57,95), (76.5,72), (76.5,95), (96,72), (96,84), (96,95)]                # clear of the two doors to the plaza
WTC7 = [m(*p) for p in [(458,258),(583,258),(567,312),(472,312)]]
H = dict(WTC3=262.0, WTC4=PLAZA+118, WTC5=PLAZA+118, WTC6=PLAZA+105, WTC7=610.0)   # 3: 239.6 ft above the plaza on the drawn elevation, 7 A; 4,5,6 C (storeys x ~13 ft)
SITE = [(-449,540),(-130,-320),(-100,-332),(622,-335),(632,-325),(622,518),(612,526)]   # B: kerb re-traced on the FEMA Fig 1-9A aerial (v0.2 ran 40-70 ft too far east and south)

# ---- Plaza features (B: aerial)
FOUNTAIN = a(987, 548)
# Ring geometry: angles and proportions from the rectified 1976 overhead photo (tools/rectify.py, fit rms 1.8 ft), absolute scale from the aerial (basin 110 px of WTC 5's 565 px = 420 ft)
FOUNTAIN_R = 41.0; RING_IN = 61.5; RING_OUT = 66.5; RING_DROP = 1.5; SEG_N = 9; SEG_A0 = 14.5; GAP_W = 11.0
LAMP_R = 87.6; LAMP_H = 40.0; TUB_R = 3.1; TUBS = [(80.4,-7.5),(70.8,-2),(78.3,3.5)]     # LAMP_H: C, scaled against people in the photo
PLANTERS = [a(x, y) for y in (560, 693) for x in (1218, 1268, 1318, 1362)]
GRANITE = a(1290, 628); STEEL = a(765, 725); MEMORIAL = a(645, 722)
TREES = [a(*p) for p in [(660,322),(700,315),(745,325),(785,322),(1420,512),(1420,745),(1420,793),(1420,843),(1420,887),(1448,207),(1448,260),
         (1190,95),(1250,95),(1305,95),(1355,95),(1010,870),(1060,870),(1110,870)]]
# ---- Plaza life (v0.4). Kinds of object seen in photos (S9 striped parasol stall, benches, flag; S10 round street planters); exact positions are ESTIMATES (C)
CAFE = [(x, y) for x in (408, 428, 448, 468, 488) for y in (126,)] + [(x, y) for x in (292, 314, 336) for y in (-66, -44, -22)]   # table with parasol and four chairs
STALLS = [(318, 268, 225), (352, 112, 180)]             # big striped parasol with a counter: x, y, facing
CARTS = [(526, 122, 180), (526, 78, 180), (92, 268, 270), (286, 22, 135)]
FLAGS = [(122, 287), (136, 287), (150, 287)]
SPEAKER_POSTS = [(34, 66), (186, -22), (380, 92), (510, 100), (40, 268), (300, -90)]     # besides a pair on every ring lamp
SHRUBS = [(24, y) for y in (84, 112, 140, 226, 250)] + [(x, -34) for x in (40, 66, 92, 168, 194)] + [(262, -100), (262, -76), (356, 60), (356, 164), (548, 60), (548, 140)]
STREET_TUBS = [(x, -300) for x in range(24, 206, 18) if abs(x-90) > 9]
BENCHES = [(36, 182, 90), (36, 152, 90), (36, 238, 90), (54, -40, 0), (80, -40, 0), (181, -40, 0), (376, 60, 0), (430, 70, 0), (470, 70, 0), (262, -88, 90)]
def speakers():                                         # every sound source: x, y, height above plaza
    import math
    return [(FOUNTAIN[0]+LAMP_R*math.cos(math.radians(SEG_A0+40*k)), FOUNTAIN[1]+LAMP_R*math.sin(math.radians(SEG_A0+40*k)), 12.) for k in range(SEG_N)]+[(x, y, 10.) for x, y in SPEAKER_POSTS]
# Street grade: level with the lobbies along West St and in front of 2 WTC on Liberty St (NCSTAR 1-7 Figs 2-4, 2-5), then rising to about plaza level at Church St (C)
def grade(x, y=0):
    t = max(0.0, min(1.0, (x-225)/(650-225))); return 18.0*t

if __name__ == "__main__":
    import math
    def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
    ok = lambda n, v, t, tol: print(("PASS" if abs(v-t) <= tol else "FAIL"), n, round(v, 2), "expected", t, "+-", tol)
    ok("roof WTC1", FL["roof"], ROOF1, .01); ok("floor 79", FL[79], 966, .01)
    ok("reference width", 58*COL_SP+2*T_CHAMFER, T_REF, .01)
    ok("base bays", 18*BASE_SP+2*(6+8/12)+2*T_CHAMFER, T_REF, .01)
    ok("tree top", FL[9]+1.21+3.83, 418+11.5/12-310, .1)  # drawing rounds floor 9 to 104 ft
    b = lambda p, i: max(q[i] for q in p)-min(q[i] for q in p)
    ok("WTC5 EW", b(WTC5,0), 420, 1); print("NOTE WTC5 plan area", round(area(WTC5)), "sq ft; FEMA text says ~120000, FEMA drawing followed")
    ok("WTC7 long side", b(WTC7,0), 330, 12); ok("WTC7 depth", b(WTC7,1), 140, 12)
    print("NOTE site outline", round(area(SITE)/43560,1), "acres to kerb; published 16 is the property, inside the pavements")
    ok("WTC3 length", math.dist(WTC3[0], WTC3[5])+math.dist(WTC3[5], WTC3[4]), 27*13, 3); ok("cover + window = pitch", CLAD_W+WINDOW_W, COL_SP, .001)
    print("tower centres", T1, T2, "fountain", FOUNTAIN)

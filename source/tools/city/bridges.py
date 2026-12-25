import zipfile,struct,sys,re
for zf in sys.argv[1:]:
    z=zipfile.ZipFile(zf); nm=[n for n in z.namelist() if n.endswith(".shp")][0][:-4]; b=z.read(nm+".shp"); f=z.read(nm+".dbf"); n,hl,rl=struct.unpack("<IHH",f[4:12]); fl=[]; o=32
    while f[o]!=13: fl.append((f[o:o+11].split(b"\0")[0].decode(),f[o+16])); o+=32
    i=100;k=0
    while i<len(b):
        ln=struct.unpack(">i",b[i+4:i+8])[0]*2; q=b[i+8:i+8+ln]; rec=f[hl+k*rl+1:hl+(k+1)*rl]; at={}; o=0
        for a,w in fl: at[a]=rec[o:o+w].decode("latin1").strip(); o+=w
        if re.search(r"Brg|Bridge",at.get("FULLNAME","")) and struct.unpack("<i",q[:4])[0]==3:
            np_,nt=struct.unpack("<ii",q[36:44]); P=struct.unpack(f"<{2*nt}d",q[44+4*np_:44+4*np_+16*nt]); print(zf[-9:-4],at["FULLNAME"],nt,"%.5f,%.5f -> %.5f,%.5f"%(P[1],P[0],P[-1],P[-2]))
        i+=8+ln;k+=1

"""Downloads NYC Open Data building outlines (current and historic) in pages. fetch.py <outdir>"""
import sys,os,json,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
O=sys.argv[1]; D="https://data.cityofnewyork.us/resource/"
def get(ds,q,f):
    p=os.path.join(O,f)
    if os.path.exists(p) and os.path.getsize(p)>2: return f,"have"
    u=D+ds+".json?"+urllib.parse.urlencode({"$query":q})
    for k in range(5):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"python-urllib"}),timeout=280).read(); n=len(json.loads(d)); open(p,"wb").write(d); return f,n
        except Exception as e: err=repr(e); time.sleep(5*(k+1))
    return f,"FAILED "+err[:120]
S="select simplify_preserve_topology(the_geom,0.000015) as g,bin,name,height_roof as h,ground_elevation as e,construction_year as y"
J=[("ipkp-snf6",S+f",demolition_year as d,last_status_type as s where demolition_year>=2001 order by objectid limit 50000 offset {o}",f"hist_{i}.json") for i,o in enumerate((0,))]
J+=[("5zhs-2jue",S+f" where construction_year<=2000 or construction_year is null order by objectid limit 50000 offset {i*50000}",f"cur_{i:02d}.json") for i in range(21)]
t=time.time()
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(lambda a:get(*a),J): print(*r,round(time.time()-t),"s",flush=True)
print("DONE")

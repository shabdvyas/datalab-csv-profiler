"""DataLab CSV Profiler - stdlib only."""
import csv, io, statistics, collections, re
from datetime import datetime

SAMPLE = """name,age,score,city,joined,active
Aarav,16,88.5,Delhi,2026-01-05,true
Meera,17,92.0,Mumbai,2026-02-11,true
Kabir,,74.5,Delhi,2026-03-02,false
Ananya,16,88.5,Pune,2026-01-20,true
Rohan,18,,Delhi,2026-04-15,true
"""

def infer(v):
    v=v.strip()
    if v=="": return "missing"
    if v.lower() in ("true","false"): return "bool"
    if re.fullmatch(r"[+-]?\d+",v): return "int"
    try: float(v); return "float"
    except ValueError: pass
    for fmt in ("%Y-%m-%d","%d/%m/%Y"):
        try: datetime.strptime(v,fmt); return "date"
        except ValueError: pass
    return "string"

def profile(text):
    rows=list(csv.DictReader(io.StringIO(text)))
    cols=rows[0].keys() if rows else []
    report={}
    for c in cols:
        vals=[r[c] for r in rows]
        types=collections.Counter(infer(v) for v in vals)
        dominant=[t for t in types if t!="missing"]
        kind=dominant[0] if len(dominant)==1 else "mixed"
        entry={"type":kind,"missing":types.get("missing",0),"unique":len(set(vals)),
               "top":collections.Counter(v for v in vals if v.strip()).most_common(3)}
        nums=[]
        for v in vals:
            try: nums.append(float(v))
            except ValueError: pass
        if nums and kind in ("int","float"):
            entry["numeric"]={"min":min(nums),"max":max(nums),"mean":round(statistics.mean(nums),3),
                "median":statistics.median(nums),"stdev":round(statistics.pstdev(nums),3) if len(nums)>1 else 0}
        report[c]=entry
    return len(rows),report

def main():
    n,report=profile(SAMPLE)
    print(f"DataLab CSV Profiler | rows={n} columns={len(report)}")
    for col,e in report.items():
        print(f"- {col}: type={e['type']} missing={e['missing']} unique={e['unique']} top={e['top']}")
        if "numeric" in e: print(f"    numeric={e['numeric']}")

if __name__=="__main__": main()

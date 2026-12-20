import json,sys
f=sys.argv[1]; 
try: d=json.load(open(f))
except Exception: d={"jobs":{}}
s=sys.stdin.read()
for m in json.loads(s)["jobs"]:
    if m.get("job_id"): d["jobs"][str(m["index"])]=m["job_id"]
json.dump(d,open(f,'w'),indent=0); print(len(d["jobs"]))

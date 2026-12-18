import sys,json,re,datetime as dt,collections
sys.path.insert(0,'/tmp/claude-0/s/210120478497/scratchpad')
from zones import ZONES
from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.results import gather, merge
from swimrisk.evaluation import bench
from swimrisk.settings import load_settings
s=load_settings(); reg=register()
copies,_=gather(Archive(),reg); days,_=bench.targets(merge(copies), s.thresholds.unsafe_ecoli)
R=[json.loads(l) for l in open('/home/user/durban-beach-quality/data/research/spills-2026-12-17/reports.jsonl')]
KEEP={'spill','overflow','river_pollution','pump_station_failure','wwtw_failure'}
pats={z:re.compile(r'\b('+'|'.join(re.escape(n) for n in names)+r')\b',re.I) for z,(b,names) in ZONES.items()}
beach_zones=collections.defaultdict(set)
for z,(bs,_) in ZONES.items():
    for b in bs: beach_zones[b].add(z)
assert set(beach_zones)<= {b.id for b in reg.beach}, set(beach_zones)-{b.id for b in reg.beach}
print('beaches without zone',[b.id for b in reg.beach if b.id not in beach_zones])
ev=collections.defaultdict(list)  # zone -> [published dates]
hit=0
for r in R:
    if r['event_type'] not in KEEP: continue
    text=' '.join(x or '' for x in (r['title'],r['place_text'],r['waterbody']))
    zs=[z for z,p in pats.items() if p.search(text)]
    if zs: hit+=1
    for z in zs: ev[z].append(dt.date.fromisoformat(r['published']))
print('reports kept',sum(r['event_type'] in KEEP for r in R),'matched',hit,{z:len(v) for z,v in ev.items()})
def recent(beach,issue,n):
    return sum(1 for z in beach_zones[beach] for p in ev[z] if issue-dt.timedelta(days=n)<=p<issue)
sel=[d for d in days if d.day>=dt.date(2017,1,1)]
base=sum(d.unsafe for d in sel)/len(sel)
print('days',len(sel),'base unsafe',f'{base:.1%}')
for n in (3,7,14,30,60):
    a=[d.unsafe for d in sel if recent(d.beach_id,d.day,n)>0]; b=[d.unsafe for d in sel if recent(d.beach_id,d.day,n)==0]
    print(f'report in last {n:2} days: with n={len(a):5} {sum(a)/max(len(a),1):.1%} | without n={len(b):5} {sum(b)/len(b):.1%}')
sel2=[d for d in sel if d.day>=dt.date(2023,4,1)]
print('2023-04+ only')
for n in (7,14,30):
    a=[d.unsafe for d in sel2 if recent(d.beach_id,d.day,n)>0]; b=[d.unsafe for d in sel2 if recent(d.beach_id,d.day,n)==0]
    print(f'report in last {n:2} days: with n={len(a):5} {sum(a)/max(len(a),1):.1%} | without n={len(b):5} {sum(b)/len(b):.1%}')

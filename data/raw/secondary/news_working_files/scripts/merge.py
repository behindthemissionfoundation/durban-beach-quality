import json,csv,re,sys,datetime as D
sys.path.insert(0,'scripts'); from manual import R,H
from collections import Counter
P=json.load(open('parsed.json')); rows=[]; flags=[]
RIV=re.compile(r'River|Works|WWTW|Canoe|Riverside|Papwa|Travis|Cherry|Moreland|Spruit$|Stalford|Blaingowry|Bridge|Road|Lane|Drive',re.I)
def isr(o): return bool(re.search('RIVER',o['sect'],re.I)) or bool(RIV.search(o['loc']) and 'Winkle' not in o['loc'])
for o in P:
    note='Talbot results image, OCR (macOS Vision)'
    sd=''
    m=re.search(r'(\d{1,2})-(\d{1,2})-(\d{2,4})',o['title']); td=None
    if m:
        a,b,y=map(int,m.groups()); td=D.date(y if y>99 else 2000+y,b,a)
    if o['date']:
        a,b,y=map(int,o['date']); y=y if y>99 else 2000+y
        try: dd=D.date(y,b,a); sd=dd.isoformat()
        except ValueError: dd=None; flags.append(('baddate',o['k'],o['dtxt']))
        if dd and td and dd.year==td.year-1 and (dd.month,dd.day)==(td.month,td.day):
            sd=td.isoformat(); note+=f'; image prints year {dd.year} but post title, upload folder and file name say {td.year}: title date used'
        elif dd and td and abs((dd-td).days)>7: note+=f'; CHECK DATE: image says {o["dtxt"][-8:]}, post title says {td}'; flags.append(('datediff',o['k'],o['dtxt'],str(td)))
    else: flags.append(('nodate',o['k'],o['loc']))
    if not o['loc']: flags.append(('noloc',o['k'],o['rawv'])); continue
    v=o['val'].strip('.,'); 
    if not re.fullmatch(r'[<>]?\d+',v): flags.append(('badval',o['k'],o['loc'],o['rawv']))
    samp='eThekwini Municipality' if re.search('thekwini',o['head'],re.I) else 'Talbot'
    ind='Enterococcus' if re.search('Enteroc',o['head'],re.I) else 'E. coli'
    raw=re.search(r'\d{1,2}\s*[-./]\s*\d{1,2}\s*[-./]\s*\d{2,4}',o['dtxt'])
    loc=o['loc']; r=isr(o)
    if r and o['sect']: loc=o['sect'].split(' WATER')[0].title()+' - '+loc
    if re.search('NORTH COAST',o['sect']) and re.search('Salt Rock|Ballito|Tiffany|Sheffield|Thompson|Willard|Shaka|Chaka',loc): note+='; OUTSIDE eThekwini (KwaDukuza)'
    rows.append(([sd,raw.group(0) if raw else '',o['pub'],loc,ind,v,samp,'page',o['link'],note+'; image '+o['img'].split('/uploads/')[-1]],r))
B=[r for r in R if 'RIVER site' not in r[9]]+[r for r,x in rows if not x]
V=[r for r in R if 'RIVER site' in r[9]]+[r for r,x in rows if x]
for fn,X in (('readings.csv',B),('river_readings.csv',V)):
    X.sort(key=lambda r:(r[0] or r[2],r[6],r[3]))
    with open(fn,'w',newline='') as f: w=csv.writer(f); w.writerow(H); w.writerows(X)
print('beach',len(B),'river',len(V)); 
for f in sorted(set(flags)): print(f)
print(Counter((r[0] or r[2])[:4] for r in B)); print(Counter(r[6] for r in B)); print(Counter(r[7] for r in B)); print('dated',sum(bool(r[0]) for r in B)); print(Counter(r[4] for r in B))
print('outside',sum('OUTSIDE' in r[9] for r in B)); print(Counter((r[6],(r[0] or r[2])[:4]) for r in B))
print('distinct sample dates',len({r[0] for r in B if r[0]}), 'distinct date+beach+sampler+value', len({(r[0],re.sub(' beach','',r[3].lower()),r[6],r[5]) for r in B if r[0]}))

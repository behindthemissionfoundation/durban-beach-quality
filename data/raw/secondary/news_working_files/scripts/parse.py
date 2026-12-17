import re,glob,csv,os,sys
idx={}
for l in open('talbot_index.tsv'):
    i,n,d,link,u,t=l.rstrip('\n').split('\t'); idx[f'{i}_{n}']=(d,link,u,t)
VAL=re.compile(r'^[^\w<>]{0,2}([<>]?\s*[\dOoIl][\dOoIl ,.]*)\s*(?:c[o0]?u?n?t?|cfu|MPN)',re.I)
out=[];bad=[]
for f in sorted(glob.glob('ocrout/*.tsv')):
    k=os.path.basename(f).split('.')[0]; d,link,u,title=idx[k]
    L=[]
    for l in open(f).read().split('\n')[1:]:
        p=l.split('\t')
        if len(p)>=6: x,y,w,h=map(float,p[:4]); L.append(dict(x=x,y=y,w=w,h=h,cy=y+h/2,cx=x+w/2,c=float(p[4]),t='\t'.join(p[5:]).strip()))
    dates=[(a['cy'],a['t']) for a in L if re.search(r'TAKEN|SAMPLE[SD]? ?(?:ON|DATE)',a['t'],re.I)]
    ds=[]
    for y,t in dates:
        m=re.search(r'(\d{1,2})\s*[-./ ]\s*(\d{1,2})\s*[-./ ]\s*(\d{2,4})',t); ds.append((y,m.groups() if m else None,t))
    titles=[(a['cy'],a['t']) for a in L if re.search(r'RESULTS',a['t'],re.I) and re.search('SAMPL',a['t'],re.I) and not re.search('TAKEN',a['t'],re.I)]
    heads=[a for a in L if re.search(r'Reading|Enteroc',a['t'],re.I)]
    stop=min([a['cy'] for a in L if re.search(r'Interpretation',a['t'],re.I)] or [2])
    vals=[a for a in L if VAL.match(a['t']) and re.search(r'\d',a['t'].split('/')[0])]
    if not vals: bad.append((k,title,'NOVALS',[a['t'] for a in L][:12])); continue
    used=set()
    for v in vals:
        cand=[a for a in L if a is not v and a not in vals and a not in heads and a['cx']<v['cx']-0.1 and abs(a['cy']-v['cy'])<0.022 and re.search('[A-Za-z]{3}',a['t'])]
        loc=min(cand,key=lambda a:abs(a['cy']-v['cy']))['t'] if cand else ''
        hs=[a for a in heads if a['cy']<v['cy'] and abs(a['cx']-v['cx'])<0.2]
        hh=(lambda Y:min([a for a in hs if Y-a['cy']<0.02],key=lambda a:abs(a['cx']-v['cx'])))(max(a['cy'] for a in hs)) if hs else None; h=hh['t'] if hh else ''
        if 'Talbot' in h and 'hekwini' in h: h='eThekwini Reading' if v['cx']>hh['cx'] else 'Talbot Reading'
        up=[q for q in ds if q[0]<v['cy']]; q=max(up) if up else (0,None,'')
        tt=[q2 for q2 in titles if q2[0]<v['cy']]; tl=max(tt)[1] if tt else ''
        raw=VAL.match(v['t']).group(1).strip(); fix=re.sub('[Oo]','0',re.sub('[Il]','1',raw)).replace(' ','')
        out.append(dict(k=k,title=title,loc=loc,head=h,val=fix,rawv=v['t'],date=q[1],dtxt=q[2],sect=tl,y=v['cy'],conf=v['c'],pub=d,link=link,img=u))
        if len(re.findall('count',v['t']))>1: bad.append((k,title,'TWO VALUES IN LINE',v['t']))
        if v['c']<0.4 or not h: bad.append((k,title,'LOWCONF/NOHEAD',loc,v['t'],v['c']))
        if not loc or not q[1] or re.search('[Oo]',raw): bad.append((k,title,'ROW',loc,v['t'],q[2]))
    # unmatched location rows
    for a in L:
        if re.search(r'Beach|Pool|Works|Club|River(?!\s*WATER)|Riverside|Lagoon|side',a['t'],re.I) and not re.search('RESULTS|POINTS|^\W*\d',a['t'],re.I) and a['cx']<0.55 and not any(o['k']==k and o['loc']==a['t'] for o in out): bad.append((k,title,'LOC w/o value',a['t'],round(a['cy'],3)))
import json; json.dump(out,open('parsed.json','w'))
from collections import Counter
print(len(out),'rows from',len(set(o['k'] for o in out)),'files'); print(Counter(o['head'] for o in out)); print(Counter(o['sect'] for o in out)); print(Counter(o['loc'] for o in out))
if len(sys.argv)>1:
    for b in bad: print(b)

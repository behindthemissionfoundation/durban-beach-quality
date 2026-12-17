import json,re,html,glob,sys
P={}
for f in sorted(glob.glob(sys.argv[1]+'/tc*.json')):
    d=json.load(open(f))
    if isinstance(d,list):
        for p in d: P.setdefault(p['id'],p)
for p in sorted(P.values(),key=lambda p:p['date']):
    c=p['content']['rendered']
    if 'esting' not in p['title']['rendered'] and 'Test Results' not in p['title']['rendered']: continue
    us=[re.sub(r'-\d+x\d+(?=\.\w+$)','',u) for u in re.findall(r'<img[^>]*?src="([^"\s]+?\.(?:png|jpe?g))',c)]
    for n,u in enumerate(dict.fromkeys(us)):
        print(p['id'],n,p['date'][:10],p['link'],u,html.unescape(p['title']['rendered']).replace(' ','_'),sep='\t')

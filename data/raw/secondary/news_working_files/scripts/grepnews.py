import sys,re
from bs4 import BeautifulSoup
for f in sys.argv[1:]:
    s=BeautifulSoup(open(f,errors='ignore').read(),'html.parser')
    d=re.findall(r'"datePublished":\s*"([^"]+)"',str(s))[:1]
    for x in s(['script','style','nav','footer']): x.decompose()
    t=s.get_text('\n',strip=True); print('=====',f,d,len(t))
    last=-1
    for m in re.finditer(r'(?i)(cfu|100 ?ml|e\.? ?coli|enterococ)',t):
        a,b=max(last,m.start()-250),m.end()+250
        w=t[max(0,m.start()-250):b]
        if m.start()<last or not re.search(r'\d{2,}',w): continue
        print('  *',t[a:b].replace('\n',' ')); last=b

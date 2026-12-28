import re,glob,json,os,pathlib
def grep(v,pat,w=200,a=0,b=9999,cap=60):
    n=0
    for f in sorted(glob.glob(f'/content/read/{v}/*.txt')):
        k=int(f[-8:-4])
        if not a<=k<b: continue
        x=re.sub(r'\s+',' ',open(f).read()); last=-999
        for m in re.finditer(pat,x,re.I):
            if m.start()-last<w: continue
            last=m.start(); n+=1
            if n<=cap: print(f'{v[:16]} n{k}: ...'+x[max(0,m.start()-w):m.end()+w])
def index(v,a,b,s=1,c=110):
    for k in range(a,b,s):
        p=pathlib.Path(f'/content/read/{v}/{k:04d}.txt')
        if p.exists(): print(v[:12],k,'|',re.sub(r'\s+',' ',p.read_text())[:c])
def full(v,a,b):
    for k in range(a,b):
        p=pathlib.Path(f'/content/read/{v}/{k:04d}.txt')
        if p.exists(): print(f'## {v[:12]} {k}: '+re.sub(r'<[^>]+>|\s+',' ',p.read_text()))
import urllib.request
N=json.load(open('/content/vol_pages.json')); print('pages',{k:v for k,v in N.items() if k in ('odhs-97','atlasshipofnewyo00atla','stellabarkofnewb00stel','logbookofkathlee1871kath')})
try:
    x=json.load(urllib.request.urlopen('https://archive.org/metadata/atlasshipofnewyo00atla/metadata',timeout=60))['result']; d=x.get('description'); print(re.sub(r'\s+',' ',' '.join(d) if isinstance(d,list) else str(d)))
except Exception as e: print(e)
J=[['logbookofkathlee1871kath',n] for n in range(256,292)]+[['odhs-97',n] for n in range(2,(N.get('odhs-97') or 420))]
pathlib.Path('/content/jobs/008_more.json').write_text(json.dumps([j for j in J if not os.path.exists(f'/content/read/{j[0]}/{j[1]:04d}.txt')]))
print('=== pierce so far'); print([int(f[-8:-4]) for f in sorted(glob.glob('/content/read/odhs-97/*.txt'))]); full('odhs-97',2,420)

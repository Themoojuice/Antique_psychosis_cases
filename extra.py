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
J=json.load(open('/content/jobs/030_random.json')); RV=sorted({v for v,n in J}); print('random volumes',len(RV),'pages',len(J),'read',sum(1 for v,n in J if os.path.exists(f'/content/read/{v}/{n:04d}.txt')))
print('=== kathleen after'); print([int(f[-8:-4]) for f in sorted(glob.glob('/content/read/logbookofkathlee1871kath/*.txt')) if int(f[-8:-4])>240][-40:]); grep('logbookofkathlee1871kath',r'\bJohn\b|Suer|Surm|Suar|Serm|confine|crazy|insane',110,241,300)
P=sorted(int(f[-8:-4]) for f in glob.glob('/content/read/odhs-97/*.txt')); print('=== peirce',len(P),P[-1])

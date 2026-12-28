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
print('=== 877'); full('ODHS-877',187,189)
D=json.load(open('/content/h/ia_logs.json')); D=D if isinstance(D,dict) else {x['identifier']:x for x in D}
for v in [k for k in ('atlasshipofnewyo00atla','fenelonshipofnew00fene','ODHS-877','palmettobarkofne00palm_0','odhs-97') if k in D or print('not listed',k)]:
    d=D[v].get('description'); d=' '.join(d) if isinstance(d,list) else str(d); print('##',v,D[v].get('imagecount'),re.sub(r'\s+',' ',d))
print([ (k,x.get('title')) for k,x in D.items() if 'solomon saltus' in str(x).lower() or ('louisa' in str(x.get('title')).lower() and '1828' in str(x))])

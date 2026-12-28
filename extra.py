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
print('=== 877'); full('ODHS-877',181,187)
print('=== fenelon'); grep('fenelonshipofnew00fene',r'Mull[ei]n|\bcooper\b|insan|Sept\w* (the )?19|\bdied\b',220,40,100); index('fenelonshipofnew00fene',55,90,3)
print('=== atlas'); index('atlasshipofnewyo00atla',0,230,7,90)

import re,glob,json,os,pathlib,base64,gzip
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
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
for q in sorted(glob.glob('/content/jobs/*.json')):
    J=json.load(open(q)); print(os.path.basename(q),len(J),'pages,',sum(1 for v,n in J if os.path.exists(f'/content/read/{v}/{int(n):04d}.txt')),'read')
print('=== kathleen after'); print([int(f[-8:-4]) for f in sorted(glob.glob('/content/read/logbookofkathlee1871kath/*.txt')) if int(f[-8:-4])>255])
grep('logbookofkathlee1871kath',r'Sue?r|Suar|Serm|Shurm|Surem|confine|crazy|insane|sick man|off duty|out of his',130,232,400)
ship('peirce',{f[-8:-4]:open(f).read() for f in sorted(glob.glob('/content/read/odhs-97/*.txt'))})
ship('kathleen',{f[-8:-4]:open(f).read() for f in sorted(glob.glob('/content/read/logbookofkathlee1871kath/*.txt')) if int(f[-8:-4])>222})

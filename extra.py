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
print('=== kathleen after'); print([int(f[-8:-4]) for f in sorted(glob.glob('/content/read/logbookofkathlee1871kath/*.txt')) if int(f[-8:-4])>225]); grep('logbookofkathlee1871kath',r'\bJohn\b|Suerm|Surm|Suar|Serm',90,232,300)
print('=== fenelon index'); index('fenelonshipofnew00fene',100,330,6)
print('=== atlas dec 1828'); grep('atlasshipofnewyo00atla',r'\bmate\b',120,196,245,40); index('atlasshipofnewyo00atla',196,245,3)
print('=== 877 index'); index('ODHS-877',100,258,5)
print('=== abbie'); grep('abbiebradfordsch00abbi_0',r'steward|medicine|drunk',160)
print('=== palmetto'); grep('palmettobarkofne00palm_0',r'nerv|prostrat|captain (is|was|quite|very) (sick|un|ill)|capt\.? (is|was|quite|very)',130,cap=30)
print('=== stella'); print([int(f[-8:-4]) for f in sorted(glob.glob('/content/read/stellabarkofnewb00stel/*.txt'))]); grep('stellabarkofnewb00stel',r'blacksmith',120); index('stellabarkofnewb00stel',0,300,1,70)
J=[['logbookofkathlee1871kath',n] for n in range(256,292)]
pathlib.Path('/content/jobs/008_more.json').write_text(json.dumps([j for j in J if not os.path.exists(f'/content/read/{j[0]}/{j[1]:04d}.txt')]))

import collections
def grep(v,pat,w=150,cap=60):
    k=0
    for f in sorted(glob.glob(f'/content/read/{v}*/*.txt')):
        x=re.sub(r'\s+',' ',open(f).read()); last=-999
        for m in re.finditer(pat,x,re.I):
            if m.start()-last<w: continue
            last=m.start(); k+=1
            if k<=cap: print('@',f.split('/')[3][:18],int(f[-8:-4]),'|',x[max(0,m.start()-w):m.end()+w])
grep('williambayliesst00will_6',r'wil?l?son|crazy|in irons')
grep('unionbark',r'steward',70)
grep('logbookofabigail1831abig',r'blossom|gilbert',120)
grep('KWM-762',r'mort[eo]n|morten',120)
pages('logbookofabigail1831abig',168,169)
Q=[json.load(open(f)) for f in sorted(glob.glob('/content/jobs/*.json'))]
for f,J in zip(sorted(glob.glob('/content/jobs/*.json')),Q): print(f.split('/')[-1],len(J),'read',sum(1 for v,n in J if os.path.exists(f'/content/read/{v}/{n:04d}.txt')))

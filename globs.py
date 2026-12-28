import re,glob,json,os,sys,time,collections
from multiprocessing import Pool
A=re.compile(r"[ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|u[iyj]{1,2}[td]{0,2}[sz]{1,2}inn|dol[sz]{1,2}in|ra{1,2}[sz]en[dt]|ra{0,1}a[sz]e(?:r|rn|n)n?[iye]|rae[sz]en[dt]|(?:ph|f)ren[ei][sz]i|(?:ph|f)ren[ei]ti|dol+[ -]?h[uy][iyjs]|m[iyj]{1,2}mer|[iyj]{1,2}lhoof|m[ea]l[ae]n[ck]{1,2}h?[oe]l|[sz]wa[ae]rmoe[dt]|droefgee?st|(?:gek|geck|dol|mal|rasent|ra[sz]end) (?:geworden|gewo[ro]d)|manie\b|\bmania\b|gek?ren[ck]{1,2}t in |onnosel|onno[sz]el|sotheij?[dt]|gek+heij?[dt]|geckheij?[dt]|ontsinn|ontzinn|insania|lunat|delire|delirium|delireer",re.I)
B=re.compile(r"(?:[sz]innen|verstan[dt]e?|her[sz]{1,2}enen|har[sz]{1,2}enen|[sz]inn?en)\b",re.I)
B2=re.compile(r"ber[oa]{1,2}[fv]|bu[iyj]{1,2}ten (?:s[iyj]{1,2}n|haa?r|haer|zijn|alle|kennis)|qu[iyj]{1,2}t|kw[iyj]{1,2}t|gekren|verloo?r|ontstel|niet wel b[iyj]|verwar|verbijst|verb[iyj]{1,2}ste|ontroof|ontroer",re.I)
PG=re.compile(r"NL-HaNA_1\.04\.02_\w+_\d{4}\w*",re.I)
def work(f):
    t=open(f,encoding='utf-8',errors='replace').read(); inv=os.path.basename(f)[:-4]
    marks=[(m.start(),m.group(0)) for m in PG.finditer(t)]; out=[]; import bisect; pos=[a for a,_ in marks]
    hits=[]
    for m in A.finditer(t): hits.append((m.start(),m.group(0)))
    for m in B.finditer(t):
        w=t[max(0,m.start()-70):m.end()+70]
        if B2.search(w): hits.append((m.start(),'~'+m.group(0)))
    hits.sort(); last=-10**9
    for s,w in hits:
        i=bisect.bisect_right(pos,s)-1; pg=marks[i][1] if i>=0 else ''
        out.append((inv,pg,w,s)); 
    return inv,len(t),len(marks),out,t[:400] if inv in ('1053','4000','10000') else ''
if __name__=='__main__':
    fs=sorted(glob.glob('/content/glob/*.txt')); t0=time.time(); H=[]; ch=pg=0; W=collections.Counter()
    with Pool(max(2,os.cpu_count())) as p:
        for k,(inv,n,m,o,h) in enumerate(p.imap_unordered(work,fs,chunksize=8)):
            ch+=n; pg+=m; H+=o
            for x in o: W[re.sub(r'[^a-z~ ]','',x[2].lower())]+=1
            if h: print('HEAD',inv,repr(h),flush=True)
            if k%1500==0: print(k,round(time.time()-t0),'s',len(H),flush=True)
    json.dump(H,open('/content/h/glob_hits.json','w')); print('files',len(fs),'chars',ch,'pages',pg,'hits',len(H),round(time.time()-t0),'s'); print(W.most_common(150))

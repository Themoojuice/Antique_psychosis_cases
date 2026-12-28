import subprocess,re,json,time,collections,os,bisect,sys
t0=time.time()
A=r"[ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|u[iyj]{1,2}[td]{0,2}[sz]{1,2}inn|dol[sz]{1,2}in|r[ae]{1,2}[sz]en[dt]|ra{1,2}[sz]ern|(ph|f)ren[ei][sz]i|(ph|f)ren[ei]ti|dol+[ -]?h[uy][iyjs]|m[iyj]{1,2}mer[ie]|[iyj]{1,2}lhoof|m[ea]l[ae]n[ck]{1,2}h?[oe]l|[sz]wa[ae]rmoe[dt]|droefgee?st|(gek|geck|dol|mal|rasent|ra[sz]end) (geworden|gewo[ro]d)|\bmanie\b|\bmania\b|gek?ren[ck]{1,2}t in |onno[sz]el|sotheij?[dt]|gek+heij?[dt]|geckheij?[dt]|on[td][sz]inn|insania|lunat|delire|delirium|delireer|her[sz]{1,2}en(en|loo)|har[sz]{1,2}en(en|loo)|[sz]innen\b|verstan[dt]e? (ber|qu|gek|ver|ont|gem|gef|gek)|(berooft|beroofd|gekrenkt|gekrenckt) van (sijn|zijn|syn|zyn|haar|haer) (verst|sin|zin)"
def rg(p): 
    r=subprocess.run(['rg','-o','-i','-b','--no-unicode','-j','2','--no-heading','--no-line-number','-g','*.txt','-e',p,'/content/glob'],capture_output=True); return r.stdout.decode('utf-8','replace').split('\n')
L=[]
parts=[r"[ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|dol[sz]{1,2}in|dol+[ -]?h[uy][iyjs]|on[td][sz]inn|u[iyj]{1,2}[td]{1,2}[sz]{1,2}inn",
r"r[ae]{1,2}[sz]en[dt] (mens|kerel|man|dol|gew|van|in |sijn|zijn|en |geworden)|ra{1,2}[sz]ern[iyj]|(ph|f)ren[ei][sz]i|(ph|f)ren[ei]ti|m[ea]l[ae]n[ck]{1,2}h?[oe]l|[sz]wa[ae]rmoe[dt]ig|droefgee?stig",
r"(gek|geck|dol|mal|rasent|ra[sz]end) (geworden|gewo[ro]d)|\bmania\b|gek?ren[ck]{1,2}t in |sotheij?[dt]|geck?heij?[dt]|insania|lunat|deliri|delireer|m[iyj]{1,2}mer(en|ing)|[iyj]{1,2}lhoof",
r"her[sz]{1,2}en(en|loo)|har[sz]{1,2}en(en|loo)|[sz]innen\b|(berooft|beroofd|gekrenkt|gekrenckt) van (sijn|zijn|syn|zyn|haar|haer) (verst|sin|zin)|verstand (berooft|beroofd|quijt|quyt|gekren|verloo|ontst)"]
for p in parts:
    x=rg(p); L+=x; print('raw',len(x),round(time.time()-t0),'s',p[:50],flush=True)
H=collections.defaultdict(list)
for l in L:
    m=re.match(r'^(.*?\.txt):(\d+):(.*)$',l)
    if m: H[m[1]].append((int(m[2]),m[3]))
B2=re.compile(r"ber[oa]{1,2}[fv]|bu[iyj]{1,2}ten|qu[iyj]{1,2}t|kw[iyj]{1,2}t|gekren|verloo?r|ontstel|niet wel|niet b[iyj]|verwar|verbijst|verb[iyj]{1,2}ste|ontroof|ontroer|beschad|swak|zwak|manq|mank|ontbr",re.I)
PG=re.compile(rb"NL-HaNA_1\.04\.02_\w+_\d{4}\w*")
SHIP=re.compile(r"\b(?:schip\w*|scheep\w*|boo?r[dt]|matroo\w*|bootsg\w*|bosschiet\w*|soldaa?e?[dt]\w*|stuurma\w*|stierma\w*|schipper\w*|chirurg\w*|sieken?troost\w*|bod[eo]m|zeer?e?ijs|reijs[e]?|reys[e]?|fluijt\w*|pinas\w*|jacht|capitein|konstap\w*|constap\w*|botteli\w*|kajuit\w*|timmerman|quartierme\w*|adelborst|korporaal|corporaal|zeevar\w*|uijtgevaren|uytgevaren|bescheijden|overboo?r[dt])\b",re.I)
out=[]; W=collections.Counter(); pages=0
for f,h in H.items():
    b=open(f,'rb').read(); marks=[(m.start(),m.group(0).decode()) for m in PG.finditer(b)]; pos=[a for a,_ in marks]; pages+=len(marks); inv=os.path.basename(f)[:-4]
    for o,w in h:
        c=b[max(0,o-450):o+500].decode('utf-8','replace'); lw=w.lower()
        if re.match(r'[sz]innen$',lw):
            z=b[max(0,o-60):o+75].decode('utf-8','replace')
            if not B2.search(z): continue
        i=bisect.bisect_right(pos,o)-1; pg=marks[i][1] if i>=0 else ''
        k=len({s.lower() for s in SHIP.findall(c)}); st=re.sub(r'[^a-z ]','',lw)[:14]; W[st]+=1
        out.append((inv,pg,w,o,k,re.sub(r'\s+',' ',c)))
print('hits',len(out),'inventories',len(H),round(time.time()-t0),'s'); print(W.most_common(200))
json.dump(out,open('/content/h/glob_hits.json','w'),ensure_ascii=False)

# Dutch East India Company papers, 1602-1799: 4.8 million scans read by machine by the GLOBALISE project (CC0, doi:10.34894/50ZYWS)
import json,re,os,subprocess,time,collections,pathlib,bisect,requests,sys
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path('/content/glob'); D.mkdir(exist_ok=True); OUT=pathlib.Path('/content/h/voc_stories.json'); t0=time.time()
S=requests.Session(); S.headers['User-Agent']='Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'
S.mount('https://',requests.adapters.HTTPAdapter(pool_connections=12,pool_maxsize=12))
def log(*a): print(round(time.time()-t0),'s',*a,flush=True)
F=[x['dataFile'] for x in S.get('https://dataverse.nl/api/datasets/:persistentId/',params={'persistentId':'doi:10.34894/50ZYWS'},timeout=120).json()['data']['latestVersion']['files']]
F=[x for x in F if x['filename'].endswith('.txt')]; log('files',len(F),round(sum(x['filesize'] for x in F)/1e9,2),'GB')
def dl(x):
    p=D/x['filename']
    if p.exists() and p.stat().st_size>0: return 0
    for k in range(5):
        try:
            r=S.get(f"https://dataverse.nl/api/access/datafile/{x['id']}",timeout=180)
            if r.status_code==200: p.write_bytes(r.content); return 0
        except Exception: pass
        time.sleep(5*(k+1))
    return 1
with ThreadPoolExecutor(10) as ex: bad=sum(ex.map(dl,F))
log('downloaded, failed',bad)
if subprocess.run('which rg',shell=True,capture_output=True).returncode: subprocess.run('apt-get -qq install -y ripgrep',shell=True,capture_output=True)
PAT=[r"[ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|dol[sz]{1,2}in|dol+[ -]?h[uy][iyjs]|on[td][sz]inn|u[iyj]{1,2}[td]{1,2}[sz]{1,2}inn",
r"r[ae]{1,2}[sz]en[dt] (mens|kerel|dol|geworden)|ra{1,2}[sz]ern[iyj]|(ph|f)ren[ei][sz]i|(ph|f)ren[ei]ti|m[ea]l[ae]n[ck]{1,2}h?[oe]l",
r"(gek|geck|dol|mal|rasent|ra[sz]end) (geworden|gewo[ro]d)|insania|lunat|deliri|delireer|[iyj]{0,2}lhoof",
r"(niet|noch|nog) (wel|regt|recht) ?(bij|by|b[iyj]{1,2}) (s[iyj]{1,2}n|z[iyj]{1,2}n|haar|haer|de)? ?[sz]innen|bu[iyj]{0,2}ten (s[iyj]{1,2}n|z[iyj]{1,2}n|haar|haer|alle)? ?([sz]innen|verstand)|(berooft|beroofd|gekrenkt|gekrenckt|onts[ae]t) van (sijn|zijn|syn|zyn|haar|haer|alle)? ?(verst|[sz]in)|[sz]innen (is |was )?(beroofd|berooft|gekrenkt)|verstand (berooft|beroofd|quijt|quyt|gekren|verloo|ontst)"]
H=[]
for p in PAT:
    r=subprocess.run(['rg','-o','-i','-b','--no-unicode','--no-heading','--no-line-number','-g','*.txt','-e',p,str(D)],capture_output=True).stdout.decode('utf-8','replace')
    n=0
    for l in r.split('\n'):
        m=re.match(r'^(.*?\.txt):(\d+):(.*)$',l)
        if m: H.append((m[1],int(m[2]),m[3])); n+=1
    log('pattern',n)
SEA=re.compile(r"\b(schip\w*|scheep\w*|boo?r[dt]|matroo\w*|bootsg\w*|bosschiet\w*|bosschijt\w*|stuurma\w*|stierma\w*|onderstuur\w*|opperstuur\w*|schipper\w*|sieken?troost\w*|bod[eo]m|zeer?e?ijs|fluijt\w*|konstap\w*|constap\w*|botteli\w*|kajuit\w*|quartierme\w*|uijtgevaren|uytgevaren|overboo?r[dt]|kok|coc?q|jonge[n]?|zeevar\w*|varend\w*|chirurg\w*|derdewaa?k|zee|hooploper|oploper|adelborst|soldaa?e?[dt]\w*|corporaal|sergeant|seylmaker|timmerman|krankbes\w*)\b",re.I)
ACT=re.compile(r"\b(hosp\w*|zieken?hui\w*|sieken?hui\w*|opgeslo\w*|vast ?ge[sz]\w*|geboei\w*|boeij\w*|ketting\w*|gesprongen|spron\w*|verdron\w*|overleden|gestorven|repatri\w*|patria|nederl\w*|vaderl\w*|gevange\w*|gequets?t|vermoord|gestoken|geslagen|dood|doot|gecureert|genesen|hersteld|ontslagen|afgezet|onbequaam|impotent)\b",re.I)
PG=re.compile(rb"NL-HaNA_1\.04\.02_\w+?_\d{4}"); YR=re.compile(r"\b(1[67]\d\d)\b"); HEAD=re.compile(r"\b[Vv]an (?:de |'t )?([A-Z][\w']+(?: [A-Z][\w']+){0,3})\s*,?\s*(?:onder dato|den|de dato|d'?o)\b[^\n]{0,40}?(1[67]\d\d)")
def norm(s): 
    s=re.sub(r'[^a-z ]',' ',s.lower().replace('ij','y').replace('ck','k').replace('gh','g')); s=re.sub(r'(.)\1',r'\1',s); return {w[:7] for w in s.split() if len(w)>4}
by=collections.defaultdict(list)
for f,o,w in H: by[f].append((o,w))
R=[]
clean=lambda s: re.sub(r'\s+',' ',re.sub(r'#\+ ---|NL-HaNA_1\.04\.02_\w+?_\d{4}\w*(\.xml)?|„|¬|#\+','',s)).strip()
for f,h in by.items():
    b=open(f,'rb').read(); inv=os.path.basename(f)[:-4]; marks=[(m.start(),m.group(0).decode()) for m in PG.finditer(b)]; pos=[a for a,_ in marks]; last=-9999
    ally=collections.Counter(YR.findall(b.decode('utf-8','replace')))
    for o,w in sorted(h):
        if o-last<500: continue
        near=b[max(0,o-260):o+300].decode('utf-8','replace'); s=len({x.lower()[:6] for x in SEA.findall(near)}); t=len({x.lower()[:6] for x in ACT.findall(near)})
        if not s: continue
        last=o; i=bisect.bisect_right(pos,o)-1; pg=marks[i][1] if i>=0 else ''
        wide=b[max(0,o-14000):o+14000].decode('utf-8','replace'); y=collections.Counter(YR.findall(wide)).most_common(1); y=y[0][0] if y and y[0][1]>=2 else (ally.most_common(1)[0][0] if ally else '')
        hd=HEAD.findall(wide[:14600]); R.append(dict(inv=inv,page=pg,offset=o,word=w,score=2*s+t,sea=s,year=y,place=hd[-1][0] if hd else '',text=clean(b[max(0,o-750):o+850].decode('utf-8','replace')),k=norm(clean(near))))
log('hits near a seafaring word',len(R)); R.sort(key=lambda r:-r['score']); K=[]; idx=collections.defaultdict(set)
for r in R:
    c=collections.Counter(j for g in r['k'] for j in idx[g]); best=None
    for j,n in c.most_common(6):
        z=K[j]['k']
        if n/max(1,len(z|r['k']))>0.42: best=j; break
    if best is not None: K[best]['copies'].append(r['page'])
    else:
        r['copies']=[]; K.append(r)
        for g in r['k']: idx[g].add(len(K)-1)
for r in K: r.pop('k')
json.dump(K,open(OUT,'w'),ensure_ascii=False); log('separate stories',len(K),collections.Counter(r['score'] for r in K).most_common(12)); print('VOCDONE',flush=True)

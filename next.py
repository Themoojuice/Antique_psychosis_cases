import subprocess
exec(open('/content/wb/lib.py').read())
import base64,gzip,collections
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>')
# 1. six newspaper stories that were flagged and not read yet
R=json.load(open('/content/h/dnz.json')); six={}
for x in R:
    u=x.get('landing_url') or ''; t=re.sub(r'\s+',' ',x.get('fulltext') or ''); d=str((x.get('date') or [''])[0])[:10]
    if d in('1895-10-22','1863-01-14','1912-12-31','1870-02-15','1901-08-01','1863-06-08','1888-04-23','1914-06-01'):
        for m in re.finditer(r'went mad|insan|going mad|madness',t):
            six.setdefault(u+' '+d,[]).append(t[max(0,m.start()-500):m.end()+600])
ship('six',six)
# 2. the other Dutch archives
O=json.load(open('/content/h/zn_hits.json')); print(len(O)); C=collections.Counter(o[0] for o in O); print(C)
print(collections.Counter(min(o[3],6) for o in O))
seen=set(); K=[]
for o in O:
    k=re.sub(r'[^a-z]','',o[4].lower())[300:380]
    if k in seen: continue
    seen.add(k); K.append(o)
print('without repeats',len(K)); K.sort(key=lambda o:-o[3]); print([ (n,sum(1 for o in K if o[3]>=n)) for n in range(0,9)])
ship('zn',[[o[0],o[1],o[2],o[3],o[4][120:820]] for o in K if o[3]>=3][:700])
# 3. South Australian shipboard diaries
import requests
S=requests.Session(); S.headers['User-Agent']='Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'
def g(u,**k):
    for i in range(3):
        try:
            r=S.get(u,timeout=60,**k)
            if r.status_code==200: return r
            print('   ',r.status_code,u); 
            if r.status_code in(403,404): return None
        except Exception as e: err=e
        time.sleep(3)
    print('   failed',u); return None
r=g('https://guides.slsa.sa.gov.au/transcripts/shipboard')
if r:
    recs=list(dict.fromkeys(re.findall(r'catalog\.slsa\.sa\.gov\.au/record=(b\d+)',r.text))); print('diaries listed',len(recs)); os.makedirs('/content/slsa',exist_ok=True); L=[]
    def rec(b):
        p=g(f'https://www.catalog.slsa.sa.gov.au/record={b}~S1')
        if not p: return []
        t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',p.text)); ti=re.search(r'Title (.{5,160}?) (?:Dates|Publication)',t); su=re.search(r'Summary (.{5,700}?) Subject',t)
        return [(b,ti[1] if ti else '',su[1] if su else '',u) for u in dict.fromkeys(re.findall(r'https?://[^"\'<> ]*?transcript[^"\'<> ]*?\.pdf',p.text,re.I))]
    with ThreadPoolExecutor(3) as ex: L=[x for q in ex.map(rec,recs) for x in q]
    print('transcripts',len(L)); subprocess.run('which pdftotext || apt-get -qq install -y poppler-utils',shell=True,capture_output=True)
    def pdf(x):
        f='/content/slsa/'+re.sub(r'\W+','_',x[3].split('/')[-1])[:80]
        if not os.path.exists(f+'.pdf'):
            q=g(x[3])
            if not q: return x+('',)
            open(f+'.pdf','wb').write(q.content)
        subprocess.run(['pdftotext','-layout',f+'.pdf',f+'.txt']); return x+(open(f+'.txt',encoding='utf-8',errors='replace').read() if os.path.exists(f+'.txt') else '',)
    with ThreadPoolExecutor(3) as ex: T=list(ex.map(pdf,L))
    json.dump(T,open('/content/h/slsa.json','w')); print('words',sum(len(x[4].split()) for x in T),[ (x[1][:40],len(x[4].split())) for x in T])
    W=re.compile(r"\b(?:insan\w*|lunat\w*|lunac\w*|mad(?:ness|man)?\b|craz[ey]\w*|derang\w*|out of (?:his|her|their) (?:mind|head|senses)|(?:lost|deprived of) (?:his |her )?(?:reason|senses)|melanchol\w*|deliri\w*|epilep\w*|convuls\w*|fits\b|a fit\b|strai(?:t|ght)[ -]?(?:jacket|waistcoat)|asylum|raving|dement\w*|unsound mind|idiot\w*|imbecil\w*|mental\w*|mania\w*|hypoc\w*|horrors|bewitch\w*|low spirit\w*|overboard|hyster\w*|home ?sick\w*|ghost\w*|spirits)\b",re.I)
    H=[]
    for b,ti,su,u,t in T:
        t=re.sub(r'\s+',' ',t)
        for m in W.finditer(t): H.append([b,ti,u,m[0],t[max(0,m.start()-260):m.end()+320]])
    print('passages',len(H),collections.Counter(h[3].lower() for h in H).most_common(40)); ship('slsa',H)

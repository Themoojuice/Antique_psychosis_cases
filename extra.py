P(sh('tail -n 2 /content/draft_run5.log; echo --; tail -n 2 /content/draft.log | cut -c1-260'))
import glob as _g
for f in sorted(_g.glob('/content/h/*_drafts2.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))
src=open('/content/wb/wide.py').read().split('W={')[0]; exec(src)
VS=json.load(open('/content/h/voc_stories.json'))
W2={393:(900,2600),477:(700,1500),483:(1500,1500),491:(900,500),504:(1600,900),520:(2600,900),521:(700,1700),550:(2200,900),553:(2600,1800),557:(3300,2600),539:(700,500),530:(300,1200),572:(2200,1500),386:(1800,900),361:(1500,1700),541:(2300,2300),215:(300,2300),567:(900,1100),586:(300,900),587:(700,700),478:(500,900),511:(900,500),350:(500,900),398:(900,300)}
ship('wide2',{str(i):page_text(VS[i]['page'],a,b+1600) for i,(a,b) in W2.items()})
import re as _r
K=[]; MW=_r.compile(r'kran[ck]+[sz]in|zinnelo|sinnelo|simelo|onzinnig|ontsinn|ijlhoof|eijlhoof|eilhoof|ylhoof|verstand|zinnen|rasend|razend|geneez|melanc',_r.I)
for f in ('3510','3511','3538','3565','3508','3509','3512','3513','3536','3537','3539','3540'):
    p=f'/content/glob/{f}.txt'
    if not os.path.exists(p): continue
    t=open(p,encoding='utf-8',errors='replace').read()
    for m in _r.finditer(r'[KkRr]in[ -]?lo[cgk]',t):
        w=t[max(0,m.start()-900):m.end()+900]
        if MW.search(w): K.append([f,m.start(),_r.findall(r'NL-HaNA_1\.04\.02_\w+?_\d{4}',t[max(0,m.start()-9000):m.start()])[-1:],_r.sub(r'\s+',' ',_r.sub(r'#\+ ---|„|¬|#\+','',t[max(0,m.start()-1200):m.end()+1500]))])
O=[]; last=('',-9999)
for k in K:
    if k[0]==last[0] and k[1]-last[1]<2300: continue
    last=(k[0],k[1]); O.append(k)
P('kinloch passages',len(K),len(O)); ship('kinloch',O)

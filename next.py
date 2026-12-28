import json,gzip,base64,re,io,zipfile,time,collections
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
def walk(z):
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if n.lower().endswith('.zip'): yield from walk(io.BytesIO(f.read(n)))
            elif n.lower().endswith('.txt'): yield n,f.read(n)
W=json.load(open('/content/wb/west_pages.json')); P={}; H=[]
NAMES={'1.05.01.02':rb'[DT][ei]v[eo]r[mn]|[Dd]e [Vv]erman|Jacob [Ss]cha[a]?de\b|Curtius|[Bb]erkenh[eo]u|Teeks|Terks',
 '1.05.03':rb'He[nm]d?t?sche[l]|Mendschel|Hensche[l]|[Hh]er[vf]e[l]d\b|Leopold|H(?:ee)?r Bird|Capt[^ ]* Bird|[Ss]olijer|[Ww]ol[sf]berg|[Mm]onsba',
 '1.05.05':rb'[Bb]ach[t]?ler|[Ww]aterman.{0,200}(?:huil|lagt|zinn|sinn)|van Bac?cop',
 '2.01.28.01':rb'[DT][ei]v[eo]r[mn]|[Dd]e [Vv]erman|Teeks|Terks|Terko|[Kk]lerck.{0,80}(?:kuur|zinn|Lun)|[Pp]onny',
 '2.01.28.02':rb'[DT][ei]v[eo]r[mn]|[Dd]e [Vv]erman|Hoyer'}
cl=lambda b:re.sub(r'\s+',' ',b.decode('utf-8','replace').replace('„','').replace('¬','').replace('&amp;','&'))
for a in ('2.01.28.01','2.01.28.02','1.05.05','1.05.21','1.05.01.01','1.05.03','1.05.01.02'):
    t0=time.time(); c=0; rx=re.compile(NAMES[a]) if a in NAMES else None; R=W.get(a,[])
    for n,raw in walk(f'/content/prod/harvest/west/{a}.zip'):
        m=re.search(r'NL-HaNA_([\d.]+)_([^/\\]+?)_(\d{4})\.txt$',n)
        if not m: continue
        c+=1; q=int(m[3])
        if any(m[2]==i and x<=q<=y for i,x,y in R): P[f'{m[1]}_{m[2]}_{m[3]}']=cl(raw)
        if rx:
            g=rx.search(raw)
            if g: t=cl(raw); s=raw[:g.start()].decode('utf-8','ignore'); j=min(len(t),len(re.sub(r'\s+',' ',s))); H.append([f'{m[1]}_{m[2]}_{m[3]}',g[0].decode('utf-8','replace')[:60],t[max(0,j-450):j+650]])
    print(a,c,'pages',len(P),len(H),round(time.time()-t0),'s',flush=True)
ship('westnear',P); ship('westnames',H)

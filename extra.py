import glob as _g,re as _r,subprocess,base64,io,urllib.request
P(sh('tail -n 3 /content/reader.log 2>/dev/null | cut -c1-300; ls /content/q* 2>/dev/null | head -20; ps aux | grep -E "reader|vllm|drafts" | grep -v grep | cut -c1-160 | head'))
def span(inv,a,b,cap=60000):
    t=open(f'/content/glob/{inv}.txt',encoding='utf-8',errors='replace').read(); i=t.find(f'NL-HaNA_1.04.02_{inv}_{a:04d}'); j=t.find(f'NL-HaNA_1.04.02_{inv}_{b:04d}')
    return _r.sub(r'\s+',' ',_r.sub(r'#\+ ---|„|¬|#\+','',t[max(0,i):(j if j>i else i+20000)]))[:cap]
def names(p,n=40,a=350,b=550,only=None):
    r=subprocess.run(['rg','-o','-i','-b','--no-unicode','--no-heading','--no-line-number','-g',only or '*.txt','-e',p,'/content/glob'],capture_output=True).stdout.decode('utf-8','replace'); out=[]; last=('',-9999)
    for l in r.split('\n'):
        m=_r.match(r'^(.*?\.txt:)?(\d+):(.*)$',l)
        if not m: continue
        f,o=(m[1][:-1] if m[1] else '/content/glob/'+only),int(m[2])
        if f==last[0] and o-last[1]<900: continue
        last=(f,o); d=open(f,'rb').read(); pg=_r.findall(rb'NL-HaNA_1\.04\.02_\w+?_\d{4}',d[max(0,o-9000):o]); out.append([pg[-1].decode() if pg else f,m[3],_r.sub(r'\s+',' ',d[max(0,o-a):o+b].decode('utf-8','replace'))])
        if len(out)>=n: break
    return out
S={'hirsch':('3293',408,414),'sultan':('3767',822,827),'saram':('4225',61,66),'soldier 1766':('3173',241,245),'baby':('4336',68,76),'beruwala':('2128',872,882)}
R={k:span(*v) for k,v in S.items()}
N={'moreels':names(r'moreels',30,900,900,'1953.txt'),'bergh4415':names(r'van d[eo][nr] ?ber[gc]?h?',14,500,900,'4415.txt'),'nettman':names(r'\bn[eo]tt?man\b',40,300,600),'cau':names(r'ondercoopm\w* ca[un]w?\b',30,300,600),'yeak':names(r'the jeak|jeak',4),'ruperti':names(r'rupert[ie]\b',10,300,500)}
P({k:len(v) for k,v in R.items()},{k:len(v) for k,v in N.items()})
ship('wide4',{**R,**N})
# where the pictures are
for u in ('https://data.globalise.huygens.knaw.nl/manifests/inventories/3915.json','https://data.globalise.huygens.knaw.nl/hdl:20.500.14722/inventory:3915.json','https://data.globalise.huygens.knaw.nl/manifests/inventories/3915','https://globalise-images.memorix.nl/'):
    try:
        q=urllib.request.Request(u,headers={'User-Agent':'research script (Antique_psychosis_cases)'}); r=urllib.request.urlopen(q,timeout=60); b=r.read(); t=b.decode('utf-8','replace'); P(u,r.status,len(b)); k=t.find('3915_0142'); P(t[max(0,k-300):k+1200] if k>=0 else t[:300])
        if k>=0: break
    except Exception as e: P(u,str(e)[:120])

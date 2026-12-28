# Transcripts of handwriting on FromThePage: one request per volume for the text, one for its details
exec(open('/content/wb/lib.py').read())
import pathlib,threading
D=pathlib.Path('/content/ftp'); D.mkdir(exist_ok=True)
SEL=[a.strip() for a in open('/content/wb/ftp_cols.txt') if a.strip()]
def col(u):
    for k in range(4):
        r,t=G(u,timeout=120)
        if not isinstance(r,Exception) and r.status_code==200:
            d=r.json(); return d.get('manifests') or [m for m in d.get('members',[]) if m.get('@type')=='sc:Manifest']
        time.sleep(5*(k+1))
    print('NOCOL',u,tx(r,100),flush=True); return []
def one(a):
    c,m=a; i=re.search(r'/iiif/(\d+)/',m['@id'])[1]; p=D/(i+'.txt')
    if p.exists(): return i,p.stat().st_size
    for k in range(4):
        r,t=G(f'https://fromthepage.com/iiif/{i}/export/plaintext/verbatim',timeout=180)
        if not isinstance(r,Exception) and r.status_code==200: p.write_text(r.text); return i,len(r.text)
        if not isinstance(r,Exception) and r.status_code==404: return i,-404
        time.sleep(6*(k+1))
    return i,-1
IDX=D/'index.json'; idx=json.load(open(IDX)) if IDX.exists() else {}
for u in SEL:
    ms=col('https://fromthepage.com/iiif/collection/'+u); t0=time.time(); n=ch=bad=0
    for m in ms: idx[re.search(r'/iiif/(\d+)/',m['@id'])[1]]=(u,m.get('label'),m['@id'])
    json.dump(idx,open(IDX,'w'))
    with ThreadPoolExecutor(5) as ex:
        for i,v in ex.map(one,[(u,m) for m in ms]):
            n+=1; ch+=max(v,0); bad+=v<0
            if n%100==0: print('  ',u,n,len(ms),ch,'chars bad',bad,round(time.time()-t0),'s',flush=True)
    print('COL',u,'works',len(ms),'chars',ch,'bad',bad,round(time.time()-t0),'s',flush=True)
print('FTPDONE',flush=True)

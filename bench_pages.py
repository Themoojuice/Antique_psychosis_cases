exec(open('/content/wb/lib.py').read())
import random,pathlib
random.seed(7); D=pathlib.Path('/content/bench'); D.mkdir(exist_ok=True)
def works(col): 
    r,t=G('https://fromthepage.com/iiif/collection/'+col); d=r.json(); return d.get('manifests') or []
def norm(s): return re.sub(r'\s+',' ',s).strip()
out=[]
for col,nw,np_ in (('ships-logs-collection',12,2),('whaling-logs',14,2),('logbooks-and-journals',10,2),('colonial-secretary-s-inwards-correspondence-s5253',6,2),('young-australia-shipboard-diary',1,3),('fanny-trundle-diary',1,2),('william-hamilton-diary',1,2),('travel-diaries-and-journals',4,1)):
    try: ms=works(col)
    except Exception as e: print(col,repr(e)[:100]); continue
    random.shuffle(ms); k=0
    for m in ms:
        if k>=nw: break
        try:
            d=G(m['@id'])[0].json(); cv=d['sequences'][0]['canvases']; st=(d.get('service') or [{}])[0]
        except Exception as e: continue
        idx=list(range(3,len(cv))) or list(range(len(cv))); random.shuffle(idx); g=0; tried=0
        for i in idx:
            if g>=np_ or tried>8: break
            tried+=1; c=cv[i]; u=[s['@id'] for s in c.get('seeAlso',[]) if s['label']=='Verbatim Plaintext']
            if not u: continue
            r,t=G(u[0]); tx_=norm(r.text) if not isinstance(r,Exception) and r.status_code==200 else ''
            if not 350<len(tx_)<4000: continue
            im=c['images'][0]['resource']; sv=im.get('service',{}).get('@id'); url=(sv+'/full/1600,/0/default.jpg') if sv else im['@id']
            r2,t=G(url)
            if isinstance(r2,Exception) or r2.status_code!=200:
                r2,t=G(im['@id'])
                if isinstance(r2,Exception) or r2.status_code!=200: continue
            fn=f"{len(out):03d}.jpg"; (D/fn).write_bytes(r2.content); out.append(dict(img=fn,col=col,work=m['label'],page=c['label'],text=r.text,url=im['@id'],ai=[s['label'] for s in c.get('seeAlso',[]) if 'AI-generated' in s['label']],st=st.get('pctTranscribed'))); g+=1
        if g: k+=1; print(col,m['label'][:60],'pages',len(cv),'transcribed',st.get('pctTranscribed'),'got',g,flush=True)
json.dump(out,open(D/'pages.json','w')); print('BENCH PAGES',len(out),collections.Counter(x['col'] for x in out))

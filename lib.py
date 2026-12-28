import requests,json,re,time,collections,os,sys,io,zipfile,threading
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'}
S=requests.Session(); S.headers.update(UA)
_a=requests.adapters.HTTPAdapter(pool_connections=32,pool_maxsize=32); S.mount('https://',_a)
def G(u,**k):
    t=time.time()
    try:
        r=S.get(u,timeout=k.pop('timeout',60),**k); return r,round(time.time()-t,1)
    except Exception as e: return e,round(time.time()-t,1)
out=[]
def P(*a): print(' '.join(str(x) for x in a),flush=True)
def tx(r,n=300):
    if isinstance(r,Exception): return 'FAIL '+type(r).__name__+' '+str(r)[:200]
    ct=r.headers.get('content-type','')
    b=r.text if any(z in ct for z in ('text','json','xml')) else f'<{len(r.content)} bytes>'
    return f"{r.status_code} {ct[:30]} len {len(r.content)} | "+re.sub(r'\s+',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',b,flags=re.S))[:n]
def done(name): 
    print(name+' END',flush=True)
import gzip,base64
def ship(name,obj):
    s=base64.b64encode(gzip.compress(json.dumps(obj,ensure_ascii=False).encode())).decode()
    print(f'<<{name}|{len(s)}|{s}>>',flush=True)

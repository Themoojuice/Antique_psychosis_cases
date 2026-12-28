import json,requests,time,pathlib,sys
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path('/content/glob'); D.mkdir(exist_ok=True)
S=requests.Session(); S.headers.update({'User-Agent':'Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'})
S.mount('https://',requests.adapters.HTTPAdapter(pool_connections=12,pool_maxsize=12))
f=[x['dataFile'] for x in json.load(open('/content/h/glob_files.json')) if x['dataFile']['filename'].endswith('.txt') or x['dataFile']['filename'].endswith('.tab') or x['dataFile']['filename'].endswith('.pdf')]
def one(x):
    p=D/x['filename']
    if p.exists() and p.stat().st_size>0: return 0
    for k in range(5):
        try:
            r=S.get(f"https://dataverse.nl/api/access/datafile/{x['id']}",timeout=120)
            if r.status_code==200: 
                p.write_bytes(r.content); return len(r.content)
            time.sleep(5*(k+1))
        except Exception: time.sleep(5*(k+1))
    return -1
t=time.time(); n=b=bad=0
with ThreadPoolExecutor(8) as ex:
    for v in ex.map(one,f):
        n+=1; b+=max(v,0); bad+=v<0
        if n%100==0: print(n,len(f),round(b/1e6),'MB',round(time.time()-t),'s bad',bad,flush=True)
print('DLDONE',n,b,bad,flush=True)

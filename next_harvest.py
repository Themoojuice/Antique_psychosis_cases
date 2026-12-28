import subprocess,os,re,json,importlib.util,time,glob,shutil,csv,sys,base64,gzip,collections
P2='/content/prod'; os.makedirs(P2+'/harvest/west',exist_ok=True); os.makedirs(P2+'/coding',exist_ok=True)
for f in ('ships_log_scraper.py','read_handwriting.py'): shutil.copy('/content/wb/stage/'+f,P2)
shutil.copy('/content/wb/stage/read_already.txt',P2+'/coding/'); sys.path.insert(0,P2)
spec=importlib.util.spec_from_file_location('prod',P2+'/ships_log_scraper.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>')
import pathlib
for a in M.WEST:
    q=pathlib.Path(f'{P2}/harvest/west/{a}'); o=pathlib.Path(f'/content/znx/{a}')
    if o.exists() and not q.exists(): shutil.move(str(o),str(q))
os.chdir(P2); print(M.HARVEST,[a for a in M.WEST if (M.HARVEST/'west'/a).exists()])
t=time.time(); W=M.harvest_west(); print(round(time.time()-t),'s'); ship('westkeys',[[r['key'],r['date'],r['diagnosis']] for r in W])
t=time.time(); D=M.harvest_diaries(); print(round(time.time()-t),'s'); ship('slsakeys',[[r['key'],r['ref'],r['date'],r['diagnosis'],r['text'][500:900],r['url']] for r in D])

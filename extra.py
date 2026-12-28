import re,glob,json,os,pathlib,base64,gzip,csv,shutil,subprocess,time,urllib.request
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
D='/content/shiptest'
if not os.path.exists(D+'/started'):
    open('/content/hold','w').close(); sh("pkill -f 'python /content/wb/[r]eader.py'; sleep 2; pkill -9 -f '[V]LLM::EngineCore'; sleep 3")
    shutil.rmtree(D,ignore_errors=True); shutil.copytree('/content/wb/stage/repo',D)
    L=list(csv.DictReader(open(D+'/data/logbooks.csv',encoding='utf-8',newline=''))); by={r['id']:r for r in L}; RV={}
    for v in sorted(os.listdir('/content/read')):
        n=len(glob.glob(f'/content/read/{v}/*.txt')); r=by.get(v); p=int((r or {}).get('pages') or 0)
        if not p:
            try: d=json.load(urllib.request.urlopen(urllib.request.Request(f'https://iiif.archive.org/iiif/{v}/manifest.json',headers={'User-Agent':'research'}),timeout=60)); p=len(d.get('items') or (d.get('sequences') or [{}])[0].get('canvases') or [])
            except Exception as e: p=0
        RV[v]=[n,p,bool(r)]
        if r and p and n>=0.95*(p-3): r.update(pages=p,read_on='2026-12-28')
    with open(D+'/data/logbooks.csv','w',encoding='utf-8',newline='') as f: w=csv.DictWriter(f,list(L[0])); w.writeheader(); w.writerows(L)
    ship('readvols',RV); print(sum(1 for r in L if r['read_on']),'volumes marked read')
    open('/content/steps.sh','w').write('''cd /content/shiptest
date; nvidia-smi --query-gpu=name,memory.used --format=csv,noheader
time python3 ships_log_scraper.py --minutes 10
date; time python3 read_handwriting.py --minutes 12
date; time python3 draft_rows.py
date; python3 save_results.py; ls -la new_rows.zip; date; echo ALLDONE
''')
    subprocess.Popen('nohup bash /content/steps.sh > /content/steps.log 2>&1 &',shell=True); open(D+'/started','w').close(); time.sleep(5)
print(open('/content/steps.log',errors='replace').read()[-7000:])

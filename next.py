import subprocess,os,re,json,importlib.util,time,glob,shutil,csv,sys,base64,gzip
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
P2='/content/prod'; os.makedirs(P2+'/harvest/volunteers',exist_ok=True); os.makedirs(P2+'/coding',exist_ok=True); os.makedirs(P2+'/data',exist_ok=True)
shutil.copy('/content/wb/stage/ships_log_scraper.py',P2); shutil.copy('/content/wb/stage/read_already.txt',P2+'/coding/')
spec=importlib.util.spec_from_file_location('prod',P2+'/ships_log_scraper.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>')
# newspapers: everything fetched on 28 December, in the scraper's own format
f=P2+'/harvest/nznews.json'
if not os.path.exists(f):
    R=json.load(open('/content/h/dnz.json')); json.dump({'done':M.NEWS_SEARCHES,'articles':{str(x['id']):dict(title=x.get('title'),text=re.sub(r'\s+',' ',x.get('fulltext') or ''),date=str((x.get('date') or [''])[0])[:10],url=x.get('landing_url')) for x in R}},open(f,'w'),ensure_ascii=False)
nz=M.harvest_nznews(); ship('nzkeys',[[r['key'],r['date'],r['url'],r['text'][520:760]] for r in nz])
# volunteers: reuse what is here
for d in ('/content/ftp','/content/ships/harvest/volunteers'):
    for p in glob.glob(d+'/*.txt'):
        q=P2+'/harvest/volunteers/'+os.path.basename(p)
        if not os.path.exists(q): shutil.copy(p,q)
print('volunteer texts here',len(os.listdir(P2+'/harvest/volunteers'))); M.DEADLINE=time.time()+60*float(os.environ.get('VOLMIN','9'))
vo=M.harvest_volunteers(); ship('volkeys',[[r['key'],r['ref'],r['date'],r['diagnosis'],r['text'],r['url']] for r in vo]); print('volunteer texts now',len(os.listdir(P2+'/harvest/volunteers')))
M.DEADLINE=None
ho=M.harvest_hospital(); ship('hoskeys',[[r['key'],r['date'],r['name'],r['ref'],r['diagnosis'],r['text'],r['url']] for r in ho])

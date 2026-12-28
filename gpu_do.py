import json,gzip,base64,re,os,sys,subprocess,importlib.util
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
os.chdir('/content/shiptest'); sys.path.insert(0,'/content/shiptest')
import ships_log_scraper as S
S.SEARCH_AGAIN=False; S.EVERYTHING=False; S.DEADLINE=None
import csv
known={r['id'] for r in csv.DictReader(open('/content/shiptest/data/catalogue_records.csv',encoding='utf-8'))}
recs=S.harvest_catalogue(); new=[r for r in recs if r['id'] not in known]; print(len(recs),'records,',len(new),'not in the list before')
F=S.flag_catalogue(recs); ship('newcat',dict(new=new,flag=F))
for r in new: print(r['ref'],'|',r['date'],'|',' '.join(r['paras'])[:260].replace('\n',' '))
print('FLAGGED',len(F))
for f in F: print('*',f['key'],'|',f['date'],'|',f['diagnosis'],'|',f['text'][:300])
print(sh('tail -n 2 /content/reader.log | cut -c1-250; find /content/read -name "*.txt" | wc -l'))

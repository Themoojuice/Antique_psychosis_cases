# test sets from my own reading, then the Dutch stories, through the language model
import json,re,os,subprocess,time,csv,random
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
H='/content/h/'; R='/content/ships'
if not os.path.exists(R): sh('git clone -q --depth 1 https://github.com/Themoojuice/Antique_psychosis_cases '+R)
sh(f'cp /content/wb/stage/ships_log_scraper.py {R}/; cd {R} && python3 ships_log_scraper.py --only whaling')
C={c['entry']:c for c in csv.DictReader(open(R+'/coding/codes_catalogue.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)}
E=[e for e in csv.DictReader(open(R+'/data/catalogue_entries.csv',encoding='utf-8')) if len(e['text'])>120 and C.get(e['entry'],{}).get('coded_by')=='read']; random.seed(5); E=random.sample(E,260)
json.dump([dict(text=e['text'],about="ship surgeon's sick list, "+e['date'],word=e['diagnosis'],key=e['entry'],ps=int(C[e['entry']]['psychosis'] or 0),group=C[e['entry']]['group']) for e in E],open(H+'cat_items.json','w'),ensure_ascii=False)
W=list(csv.DictReader(open(R+'/found/flagged_whaling.csv',encoding='utf-8')))
json.dump([dict(text=w['text'],about='whaling log or shipping ledger, '+w['ref']+' '+w['date'],word=w['diagnosis'],key=w['key']) for w in W],open(H+'whal_items.json','w'),ensure_ascii=False)
V=json.load(open(H+'voc_stories.json')); json.dump([dict(text=v['text'],about=f"Dutch East India Company paper{', written at or about '+v['place'] if v['place'] else ''}, around {v['year']}",word=v['word']) for v in V],open(H+'voc_items.json','w'),ensure_ascii=False)
print('catalogue',len(E),'whaling',len(W),'voc',len(V),flush=True)
open('/content/hold','w').write('1'); sh("pkill -f 'python /content/wb/[r]eader.py'"); time.sleep(4); sh("pkill -9 -f '[V]LLM::EngineCore'"); time.sleep(4)
r=subprocess.run(f'/content/v/bin/python /content/wb/draft.py {H}cat_items.json {H}whal_items.json {H}voc_items.json > /content/draft.log 2>&1',shell=True)
os.remove('/content/hold'); print('drafting finished',r.returncode,flush=True)
subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True)

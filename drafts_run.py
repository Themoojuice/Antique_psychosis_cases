# stops the page reader for a few minutes, lets the language model draft rows, then starts the reader again
import json,re,os,subprocess,time,requests
from concurrent.futures import ThreadPoolExecutor
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
H='/content/h/'; S=requests.Session(); S.headers['User-Agent']='Antique-psychosis-cases research script (github.com/Themoojuice/Antique_psychosis_cases)'
if not os.path.exists(H+'gold_items.json'):
    G=json.load(open('/content/wb/gold.json'))
    def rec(i):
        for k in range(5):
            try:
                r=S.get(f'https://api.digitalnz.org/records/{i}.json',params={'fields':'id,title,fulltext,date'},timeout=60)
                if r.status_code==200: return i,r.json()['record']
            except Exception: pass
            time.sleep(3*(k+1))
        return i,None
    with ThreadPoolExecutor(4) as ex: R=dict(ex.map(rec,sorted({g[0] for g in G})))
    I=[]
    for n,(i,a,l,lab,ps) in enumerate(G):
        r=R.get(i)
        if not r: I.append(dict(text='',label=lab,ps=ps,n=n)); continue
        t=re.sub(r'\s+',' ',r.get('fulltext') or ''); d=str((r.get('date') or [''])[0])[:10]
        I.append(dict(text=t[max(0,a-500):a+l+700],about='New Zealand newspaper, '+d+', headed '+str(r.get('title'))[:80],word='',label=lab,ps=ps,n=n))
    json.dump(I,open(H+'gold_items.json','w'),ensure_ascii=False); print('gold',len(I),'missing',sum(1 for x in I if not x['text']),flush=True)
V=json.load(open(H+'voc_stories.json')); json.dump([dict(text=v['text'],about=f"Dutch East India Company paper{', written at or about '+v['place'] if v['place'] else ''}, around {v['year']}",word=v['word']) for v in V],open(H+'voc_items.json','w'),ensure_ascii=False); print('voc',len(V),flush=True)
open('/content/hold','w').write('1'); sh("pkill -f 'python /content/wb/[r]eader.py'"); time.sleep(4); sh("pkill -9 -f '[V]LLM::EngineCore'"); time.sleep(4)
r=subprocess.run(f'/content/v/bin/python /content/wb/draft.py {H}gold_items.json {H}voc_items.json > /content/draft.log 2>&1',shell=True)
os.remove('/content/hold'); print('drafting finished',r.returncode,flush=True)
subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True)

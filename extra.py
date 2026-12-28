if not os.path.exists('/content/voc.log'): subprocess.Popen('nohup nice -n 15 python3 /content/wb/voc.py > /content/voc.log 2>&1 &',shell=True); time.sleep(2)
vl=open('/content/voc.log').read()
if 'VOCDONE' in vl and not os.path.exists('/content/draft_run.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run.py > /content/draft_run.log 2>&1 &',shell=True); print('drafting run started')
P(sh('tail -n 4 /content/voc.log; echo --; tail -n 3 /content/draft_run.log; echo --; grep -h Error /content/draft.log | tail -2 | cut -c1-400; tail -n 3 /content/draft.log | cut -c1-300; ls /content/glob | wc -l'))
if not os.path.exists('/content/h/gold_items.json'):
    for i in (2715679,1937524):
        r,t=G(f'https://api.digitalnz.org/records/{i}.json',params={'fields':'id,title,fulltext,date'},timeout=40); P('TEST',i,t,tx(r,200))

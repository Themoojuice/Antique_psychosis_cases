if not os.path.exists('/content/draft_run3.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run3.py > /content/draft_run3.log 2>&1 &',shell=True); time.sleep(12)
P(sh('tail -n 4 /content/draft_run3.log; echo --; grep -h Error /content/draft.log | tail -2 | cut -c1-500; tail -n 3 /content/draft.log | cut -c1-300'))
V=json.load(open('/content/h/voc_stories.json')); k=(len(V)+4)//5
for i in range(5): ship(f'voc{i}',[[v['inv'],v['page'],v['word'],v['score'],v['sea'],v['year'],v['place'],v['text'],v['copies']] for v in V[i*k:(i+1)*k]])

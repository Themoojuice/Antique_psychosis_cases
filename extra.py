if not os.path.exists('/content/draft_run5.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run5.py > /content/draft_run5.log 2>&1 &',shell=True); time.sleep(6)
P(sh('tail -n 3 /content/draft_run5.log; echo --; tail -n 4 /content/draft.log | cut -c1-260'))
import glob as _g
for f in sorted(_g.glob('/content/h/*_drafts2.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))

P(sh('tail -n 2 /content/draft_run5.log; echo --; tail -n 3 /content/draft.log | cut -c1-260'))
import glob as _g
for f in sorted(_g.glob('/content/h/*_drafts2.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))
exec(open('/content/wb/wide.py').read())

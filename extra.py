P(sh('tail -n 3 /content/draft_run4.log; echo --; tail -n 3 /content/draft.log | cut -c1-260'))
import glob as _g
for f in sorted(_g.glob('/content/h/*_drafts.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))
if os.path.exists('/content/h/cat_items.json'): ship('cat_items',json.load(open('/content/h/cat_items.json')))
if os.path.exists('/content/h/whal_items.json'): ship('whal_items',json.load(open('/content/h/whal_items.json')))

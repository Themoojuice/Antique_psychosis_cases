P(sh('tail -n 2 /content/draft_run4.log; echo --; grep -h -E "Error|OOM|LOADED|DRAFTDONE|_items.json" /content/draft.log | tail -6 | cut -c1-300; tail -n 1 /content/draft.log | cut -c1-200'))
import glob as _g
for f in sorted(_g.glob('/content/h/*_drafts.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))

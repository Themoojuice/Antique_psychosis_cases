P(sh('tail -n 3 /content/draft_run4.log; echo --; tail -n 6 /content/draft.log | cut -c1-260; ls -la /content/h/*drafts*; ps aux | grep -c "[d]raft.py"'))
import glob as _g
for f in sorted(_g.glob('/content/h/*_drafts.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))

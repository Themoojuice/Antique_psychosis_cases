P(sh('tail -n 2 /content/draft_run5.log; echo --; tail -n 2 /content/draft.log | cut -c1-260'))
import glob as _g,re as _r
for f in sorted(_g.glob('/content/h/voc*_drafts2.json'))+sorted(_g.glob('/content/h/whal*_drafts2.json')):
    n=os.path.basename(f)[:-5]; ship(n,json.load(open(f)))
def span(inv,a,b):
    t=open(f'/content/glob/{inv}.txt',encoding='utf-8',errors='replace').read(); i=t.find(f'NL-HaNA_1.04.02_{inv}_{a:04d}'); j=t.find(f'NL-HaNA_1.04.02_{inv}_{b:04d}')
    return _r.sub(r'\s+',' ',_r.sub(r'#\+ ---|„|¬|#\+','',t[max(0,i):(j if j>i else i+20000)]))
ship('kin2',{'3510_179_185':span('3510',179,185),'3538_646_652':span('3538',646,652),'3509_605_619':span('3509',605,619),'3538_793_800':span('3538',793,800)})
VS=json.load(open('/content/h/voc_stories.json'))
ship('voctail',[[i,v['page'],v['offset']] for i,v in enumerate(VS) if i>=640])

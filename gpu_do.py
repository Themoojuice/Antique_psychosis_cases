import json,gzip,base64,re,os,glob,sys,importlib.util,subprocess
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
spec=importlib.util.spec_from_file_location('rh','/content/wb/stage/read_handwriting.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M); out=[]; cnt={}
seen=set(json.load(open('/content/seen_flags.json'))) if os.path.exists('/content/seen_flags.json') else set()
for v in sorted(os.listdir('/content/read')):
    P={int(f[-8:-4]):open(f,encoding='utf-8',errors='replace').read() for f in glob.glob(f'/content/read/{v}/*.txt')}; real=[n for n,t in P.items() if t.strip()]
    F=M.flag(v,'','',P); cnt[v]=[len(P),len(real),len(F),max(P) if P else 0]
    for r in F:
        t=r['text']; m=re.search(re.escape(r['diagnosis'].split(';')[0]),t,re.I); out.append([r['key'],r['diagnosis'],t[max(0,m.start()-250):m.start()+450] if m else t[:600]])
new=[o for o in out if o[0] not in seen]; json.dump([o[0] for o in out],open('/content/seen_flags.json','w'))
ship('prodflags2',out); ship('readcounts2',cnt); print(len(out),'flagged,',len(new),'new since last look')
if seen:
    for o in new: print('*',o[0],'<',o[1],'>',re.sub(r'\s+',' ',o[2])[:560])
print(sh('tail -n 1 /content/reader.log | cut -c1-250; find /content/read -name "*.txt" | wc -l; ls /content/jobs; date'))

import csv
S={r['id']:[int(r['flagged'] or 0),r['pages'],r['title'][:60]] for r in csv.DictReader(open('/content/shiptest/data/logbooks.csv',encoding='utf-8')) if r['read_on']}
print('READ IN THE TEST',json.dumps(S))

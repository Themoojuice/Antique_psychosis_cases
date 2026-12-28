import json,gzip,base64,re,os,glob,sys,importlib.util,subprocess,pathlib,csv,time
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
if 'ALLDONE' in open('/content/steps.log',errors='replace').read():
    D='/content/shiptest'; T=lambda f:open(D+f,encoding='utf-8').read() if os.path.exists(D+f) else ''
    print(T('/coding/added_by_machine.tsv')[-6000:]); print(T('/coding/machine_said_no.tsv')[-3000:])
    if not os.path.exists('/content/flagged_once'):
        spec=importlib.util.spec_from_file_location('rh','/content/wb/stage/read_handwriting.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M); out=[]; cnt={}
        for v in sorted(os.listdir('/content/read')):
            P={int(f[-8:-4]):open(f,encoding='utf-8',errors='replace').read() for f in glob.glob(f'/content/read/{v}/*.txt')}; real=[n for n,t in P.items() if t.strip()]
            F=M.flag(v,'','',P); cnt[v]=[len(P),len(real),len(F)]; out+=[[r['key'],r['diagnosis'],r['text'][:900] if len(r['text'])<900 else r['text'][max(0,re.search(re.escape(r['diagnosis'].split(';')[0]),r['text'],re.I).start()-200) if re.search(re.escape(r['diagnosis'].split(';')[0]),r['text'],re.I) else 0:][:600]] for r in F]
        ship('prodflags',out); ship('readcounts',cnt); pathlib.Path('/content/flagged_once').write_text('')
    if not sh("pgrep -f 'python /content/wb/[r]eader.py'").strip():
        if os.path.exists('/content/jobs/031_trouble.json'): os.rename('/content/jobs/031_trouble.json','/content/jobs/005_trouble.json')
        if os.path.exists('/content/hold'): os.remove('/content/hold')
        subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True); time.sleep(1); print('started reader')
    print(sh('tail -n 2 /content/reader.log | cut -c1-250; find /content/read -name "*.txt" | wc -l'))

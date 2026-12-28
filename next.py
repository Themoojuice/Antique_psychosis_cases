import subprocess,os,re,json,importlib.util,time,glob,shutil,csv,sys,base64,gzip,collections,pathlib,zipfile
P2='/content/prod'; os.makedirs(P2+'/harvest/west',exist_ok=True); os.makedirs(P2+'/coding',exist_ok=True)
for f in ('ships_log_scraper.py','read_handwriting.py'): shutil.copy('/content/wb/stage/'+f,P2)
shutil.copy('/content/wb/stage/read_already.txt',P2+'/coding/'); sys.path.insert(0,P2)
spec=importlib.util.spec_from_file_location('prod',P2+'/ships_log_scraper.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
os.chdir(P2); print(sorted(os.listdir('/content/zn')) if os.path.exists('/content/zn') else 'no zips')
for a in M.WEST:
    z=f'{P2}/harvest/west/{a}.zip'
    for c in (f'/content/zn/{a}.zip',f'/content/zn/HTR results {a} TXT.zip'):
        if os.path.exists(c) and not os.path.exists(z): shutil.copy(c,z)
    print(a, os.path.exists(z), end='; ')
print()
# --- years for a few volumes, the first solo sailor, and whole pages of the best cases
want=json.load(open('/content/wb/pages.json')); T={}
cl=lambda b:re.sub(r'\s+',' ',b.decode('utf-8','replace').replace('„','').replace('¬','').replace('&amp;','&'))
SH=re.compile(r'[Ss]ch?[ae]c?k+[fv]?[eo]*[ro]*[dt]|[Ss]h?a[ck]+el?[fv]o|[Pp]orth?smouth|[Pp]ortsmond',re.I); hits=[]; VY={}
for a in ('1.05.03','1.05.01.02','1.05.21','2.01.28.01'):
    z=f'{P2}/harvest/west/{a}.zip'
    if not os.path.exists(z): print('no',a); continue
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            m=re.search(r'NL-HaNA_([\d.]+)_(.+?)_(\d{4})\.txt$',n)
            if not m: continue
            k=f'{m[1]}_{m[2]}_{m[3]}'; v=f'{m[1]}_{m[2]}'
            if v in want['years']: VY.setdefault(v,collections.Counter()).update((y,int(m[3])//25) for y in re.findall(r'\b1[67]\d\d\b|\b180\d\b',f.read(n).decode('utf-8','replace')))
            if k in want['pages']: T[k]=cl(f.read(n))
            if a=='1.05.03':
                t=cl(f.read(n)); q=SH.search(t)
                if q: hits.append([k,q[0],t[max(0,q.start()-500):q.end()+700]])
ship('fullpages',T); ship('shack',hits); print({v:c.most_common(9) for v,c in VY.items()})
t=time.time(); W=M.harvest_west(); print(round(time.time()-t),'s'); ship('westkeys',[[r['key'],r['date'],r['diagnosis']] for r in W])
t=time.time(); D=M.harvest_diaries(); print(round(time.time()-t),'s'); ship('slsakeys',[[r['key'],r['ref'],r['date'],r['diagnosis'],r['text'][500:900],r['url']] for r in D])

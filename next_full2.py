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
SH=re.compile(r'[Ss][ck]{0,2}h?[ae]{1,2}c?k+[eo]?[fv]+[oe]{1,2}[r]?[dt]?|[Pp]o[re]{1,3}[td]?h?smouth|[Pp]ortsmond|[Pp]orstsmouth|[Nn]ew ?[Hh]amps',re.I); hits=[]; VY={}
near={}
for v,n in want['near']: near.setdefault(v,[]).append(n)
for a in ('1.05.01.01','1.05.02','1.05.03','1.05.01.02','1.05.05','1.05.21','2.01.28.01','2.01.28.02'):
    z=f'{P2}/harvest/west/{a}.zip'; c=0
    if not os.path.exists(z): print('no',a); continue
    for n,raw in M.zipped_texts(z):
        m=re.search(r'NL-HaNA_([\d.]+)_([^/]+?)_(\d{4})\.txt$',n)
        if not m: continue
        c+=1; k=f'{m[1]}_{m[2]}_{m[3]}'; v=f'{m[1]}_{m[2]}'; q=int(m[3])
        if v in near and any(abs(q-x)<=40 for x in near[v]):
            y=re.findall(r'\b1[67]\d\d\b|\b180\d\b',raw.decode('utf-8','replace'))
            if y: VY.setdefault(v,[]).append((q,sorted(set(y))))
        if k in want['pages']: T[k]=cl(raw)
        if a in ('1.05.03','1.05.01.02'):
            t=cl(raw); g=SH.search(t)
            if g: hits.append([k,g[0],t[max(0,g.start()-500):g.end()+900]])
    print(a,c,'pages',len(T),len(hits),flush=True)
ship('fullpages',T); ship('shack',hits); ship('nearyears',{v:sorted(x) for v,x in VY.items()})
t=time.time(); W=M.harvest_west(); print(round(time.time()-t),'s'); ship('westkeys',[[r['key'],r['date'],r['diagnosis']] for r in W])
t=time.time(); D=M.harvest_diaries(); print(round(time.time()-t),'s'); ship('slsakeys',[[r['key'],r['ref'],r['date'],r['diagnosis'],r['text'][500:900],r['url']] for r in D])

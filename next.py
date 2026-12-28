import subprocess,os,re,json,importlib.util,time,glob,shutil,csv,sys,base64,gzip,collections
P2='/content/prod'; os.makedirs(P2+'/harvest/west',exist_ok=True); os.makedirs(P2+'/coding',exist_ok=True)
for f in ('ships_log_scraper.py','read_handwriting.py'): shutil.copy('/content/wb/stage/'+f,P2)
shutil.copy('/content/wb/stage/read_already.txt',P2+'/coding/'); sys.path.insert(0,P2)
spec=importlib.util.spec_from_file_location('prod',P2+'/ships_log_scraper.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>')
print(subprocess.run('du -shL /content/zn/* /content/znx/*',shell=True,capture_output=True,text=True).stdout)
for a in M.WEST:
    q=f'{P2}/harvest/west/{a}'
    if not os.path.exists(q): os.symlink(f'/content/znx/{a}',q)
# rglob does not follow links: hand over real paths
import pathlib
for a in M.WEST:
    q=pathlib.Path(f'{P2}/harvest/west/{a}')
    if q.is_symlink(): q.unlink(); shutil.move(f'/content/znx/{a}',str(q))
t=time.time(); W=M.harvest_west(); print(round(time.time()-t),'s'); ship('westkeys',[[r['key'],r['date'],r['diagnosis']] for r in W])
t=time.time(); D=M.harvest_diaries(); print(round(time.time()-t),'s'); ship('slsakeys',[[r['key'],r['ref'],r['date'],r['diagnosis'],r['text'][500:900],r['url']] for r in D])
# longer texts of the stories picked out by hand
pick=json.load(open('/content/wb/wic_pick.json')); F={}
for p in list(pathlib.Path(P2+'/harvest/west').rglob('*.txt'))+list(pathlib.Path('/content/znx').rglob('*.txt')):
    m=re.search(r'NL-HaNA_([\d.]+)_(.+?)_(\d{4})\.txt$',p.name.replace('\\','/'))
    if m: F[(m[1],m[2],int(m[3]))]=p
cl=lambda p:re.sub(r'\s+',' ',p.read_text(encoding='utf-8',errors='replace').replace('„','').replace('¬','').replace('&amp;','&').replace('amp;',''))
Y=re.compile(r'\b1[67]\d\d\b|\b180\d\b'); inv={}
out=[]
for i,tier,arch,path,w,sig in pick:
    m=re.search(r'NL-HaNA_([\d.]+)_(.+?)_(\d{4})\.txt',path); k=(m[1],m[2],int(m[3])); t=cl(F[k]); pr=cl(F[(k[0],k[1],k[2]-1)]) if (k[0],k[1],k[2]-1) in F else ''; nx=cl(F[(k[0],k[1],k[2]+1)]) if (k[0],k[1],k[2]+1) in F else ''
    at=t.lower().find(re.sub(r'\s+',' ',w.lower())); at=at if at>=0 else len(t)//2
    whole=pr+' // '+t+' // '+nx; at+=len(pr)+4; a,b=(620,760) if tier==1 else (230,290)
    c=collections.Counter(y for n in range(k[2]-12,k[2]+13) if (k[0],k[1],n) in F for y in Y.findall(cl(F[(k[0],k[1],n)])))
    if k[:2] not in inv: inv[k[:2]]=[y for y,_ in collections.Counter(y for q in F if q[:2]==k[:2] for y in Y.findall(F[q].read_text(encoding='utf-8',errors='replace'))).most_common(3)]
    out.append([i,tier,f'{k[0]}_{k[1]}_{k[2]:04d}',c.most_common(3),inv[k[:2]],whole[max(0,at-a):at+b]])
ship('wicpick',out)

import subprocess,os,re,json,importlib.util,time,glob,shutil,csv,sys,base64,gzip,collections
P2='/content/prod'; os.makedirs(P2+'/harvest/west',exist_ok=True); os.makedirs(P2+'/coding',exist_ok=True)
for f in ('ships_log_scraper.py','read_handwriting.py'): shutil.copy('/content/wb/stage/'+f,P2)
shutil.copy('/content/wb/stage/read_already.txt',P2+'/coding/'); sys.path.insert(0,P2)
spec=importlib.util.spec_from_file_location('prod',P2+'/ships_log_scraper.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>')
import pathlib
for a in M.WEST:
    q=pathlib.Path(f'{P2}/harvest/west/{a}'); o=pathlib.Path(f'/content/znx/{a}')
    if o.exists() and not q.exists(): shutil.move(str(o),str(q))
os.chdir(P2); print(M.HARVEST,[a for a in M.WEST if (M.HARVEST/'west'/a).exists()])
# longer texts of the stories picked out by hand
pick=json.load(open('/content/wb/wic_pick.json')); inv={}; out=[]; DIR={}
cl=lambda p:re.sub(r'\s+',' ',p.read_text(encoding='utf-8',errors='replace').replace('„','').replace('¬','').replace('&amp;','&').replace('amp;',''))
Y=re.compile(r'\b1[67]\d\d\b|\b180\d\b')
def folder(arch,path):
    rel=path.replace('\\','/').rsplit('/',1)[0] if '/' in path.replace('\\','/') else ''
    if (arch,rel) not in DIR:
        d=None
        for base in (f'{P2}/harvest/west/{arch}',f'/content/znx/{arch}'):
            if os.path.exists(base):
                f=glob.glob(f'{base}/**/{path.replace(chr(92),"/").rsplit("/",1)[-1]}',recursive=True) or [x for x in glob.glob(f'{base}/**/*',recursive=True) if x.endswith(path.replace(chr(92),"/").rsplit("/",1)[-1])]
                if f: d=os.path.dirname(f[0]); break
        F={}
        for x in os.listdir(d or '/content/none') if d else []:
            m=re.search(r'NL-HaNA_([\d.]+)_(.+?)_(\d{4})\.txt$',x)
            if m: F[(m[1],m[2],int(m[3]))]=pathlib.Path(d)/x
        DIR[(arch,rel)]=F
    return DIR[(arch,rel)]
t0=time.time()
for i,tier,arch,path,w,sig in pick:
    m=re.search(r'NL-HaNA_([\d.]+)_(.+?)_(\d{4})\.txt',path); k=(m[1],m[2],int(m[3])); F=folder(arch,path)
    if k not in F: print('missing',i,k); continue
    t=cl(F[k]); pr=cl(F[(k[0],k[1],k[2]-1)]) if (k[0],k[1],k[2]-1) in F else ''; nx=cl(F[(k[0],k[1],k[2]+1)]) if (k[0],k[1],k[2]+1) in F else ''
    at=t.lower().find(re.sub(r'\s+',' ',w.lower())); at=at if at>=0 else len(t)//2
    whole=pr+' // '+t+' // '+nx; at+=len(pr)+4; a,b=(900,1100) if tier==1 else (420,520)
    c=collections.Counter(y for n in range(k[2]-12,k[2]+13) if (k[0],k[1],n) in F for y in Y.findall(cl(F[(k[0],k[1],n)])))
    if k[:2] not in inv: inv[k[:2]]=[y for y,_ in collections.Counter(y for q in F if q[:2]==k[:2] for y in Y.findall(F[q].read_text(encoding='utf-8',errors='replace'))).most_common(3)]
    out.append([i,tier,f'{k[0]}_{k[1]}_{k[2]:04d}',c.most_common(3),inv[k[:2]],whole[max(0,at-a):at+b]])
print(round(time.time()-t0),'s',len(out)); ship('wicpick',out)
ship('volumes',sorted(int(os.path.basename(x)[:-4]) if os.path.basename(x)[:-4].isdigit() else os.path.basename(x)[:-4] for x in glob.glob(P2+'/harvest/volunteers/*.txt')))

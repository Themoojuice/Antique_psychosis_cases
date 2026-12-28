import subprocess
exec(open('/content/wb/lib.py').read())
import bisect
A=[r"[ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|dol[sz]{1,2}in|dol+[ -]?h[uy][iyjs]|on[td][sz]inn|u[iyj]{1,2}[td]{1,2}[sz]{1,2}inn",
r"r[ae]{1,2}[sz]en[dt] (mens|kerel|man|dol|geworden)|ra{1,2}[sz]ern[iyj]|(ph|f)ren[ei][sz]i|(ph|f)ren[ei]ti|m[ea]l[ae]n[ck]{1,2}h?[oe]l",
r"(gek|geck|dol|mal|ra[sz]en[dt]) (geworden|gewo[ro]d)|\bmania\b|gek?ren[ck]{1,2}t in |geck?heij?[dt]|insania|lunat|deliri|delireer|\bm[iyj]{1,2}mer(en|ing)|[iyj]{0,2}lhoof",
r"her[sz]{1,2}enloo|har[sz]{1,2}enloo|(berooft|beroofd|gekrenkt|gekrenckt) van (sijn|zijn|syn|zyn|haar|haer) (verst|sin|zin)|verstand (berooft|beroofd|quijt|quyt|gekren|verloo|ontst)|buy?i?j?ten (sijn|zijn|syn|zyn|haar|haer) (verst|sin|zin)"]
LIFE=re.compile(r"\b(schip\w*|scheep\w*|boo?r[dt]|matroo\w*|bootsg\w*|bosschiet\w*|stuurma\w*|stierma\w*|schipper\w*|sieken?troost\w*|bod[eo]m|zeer?e?ijs|fluijt\w*|konstap\w*|constap\w*|botteli\w*|kajuit\w*|quartierme\w*|adelborst|zeevar\w*|uijtgevaren|uytgevaren|overboo?r[dt]|soldaa?e?[dt]\w*|korporaal|corporaal|oploper|kok|coc?q|jonge[n]?|chirurg\w*|derdewaa?k|onderstuur\w*|zee|slaa?v\w*|slaeff\w*|capitein|capt)\b",re.I)
def run(root,tag):
    H=[]
    for p in A:
        r=subprocess.run(['rg','-o','-i','-b','--no-unicode','--no-heading','--no-line-number','-e',p,root],capture_output=True).stdout.decode('utf-8','replace').split('\n')
        for l in r:
            m=re.match(r'^(.*?):(\d+):(.*)$',l)
            if m: H.append((m[1],int(m[2]),m[3]))
    out=[]
    for f,o,w in H:
        b=open(f,'rb').read(); c=re.sub(r'\s+',' ',b[max(0,o-420):o+520].decode('utf-8','replace')); near=c[180:720]
        out.append((f[len(root)+1:],w,len({s.lower() for s in LIFE.findall(near)}),c))
    P(tag,len(out),collections.Counter(re.sub(r'[^a-z]','',w.lower())[:7] for _,w,_,_ in out).most_common(40)); return out
import zipfile
def unz(d):
    n=0
    for f in list(os.walk(d)):
        for a in f[2]:
            if a.endswith('.zip'):
                p=os.path.join(f[0],a)
                try: zipfile.ZipFile(p).extractall(p[:-4]); os.remove(p); n+=1
                except Exception as e: P('bad zip',p,e)
    return d,n
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(unz,['/content/znx/'+d for d in os.listdir('/content/znx')]): P(r)
P(subprocess.run('find /content/znx -type f | shuf -n 8; du -sh /content/znx',shell=True,capture_output=True,text=True).stdout)
O=[]
for d in sorted(os.listdir('/content/znx')): O+=[(d,)+x for x in run('/content/znx/'+d,d)]
json.dump(O,open('/content/h/zn_hits.json','w'),ensure_ascii=False)

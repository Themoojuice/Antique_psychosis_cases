exec(open('/content/wb/dutch1.py').read())
r,s=G('https://zenodo.org/api/records/11209325'); 
for f in sorted(r.json().get('files',[]),key=lambda f:f['key']): P('ZF',f['key'],round(f['size']/1e6),'MB')
P(re.sub(r'<[^>]+>',' ',r.json()['metadata'].get('description',''))[:3000])
# naval-history.net logs of 1913-1922
r,s=G('https://www.naval-history.net/OWShips-LogBooksWW1.htm'); L=sorted(set(re.findall(r'href="(OWShips-WW1[^"#]+)"',r.text)))
os.makedirs('/content/nh',exist_ok=True)
def g(u):
    p='/content/nh/'+u.replace('/','_')
    if os.path.exists(p): return u,open(p,encoding='utf-8').read()
    r,s=G('https://www.naval-history.net/'+u)
    if isinstance(r,Exception) or r.status_code!=200: return u,''
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',r.text,flags=re.S)))); open(p,'w').write(t); return u,t
import html
with ThreadPoolExecutor(8) as ex: X=list(ex.map(g,L))
P('NH pages',len(X),'empty',sum(not t for u,t in X),'chars',sum(len(t) for u,t in X))
RX=re.compile(r"insan|lunat|\bmental|deranged|\bmad\b|madness|delusion|melanchol|hallucin|\bmania|neurasthen|shell ?shock|nervous (break|debil|prost)|nerves\b|asylum|unsound mind|delirium|delirious|epilep|\bfits?\b(?! for| to| of the| and| out| new)|straight ?jacket|strait|\bcrazy|raving|padded",re.I)
N=[]
for u,t in X:
    for m in RX.finditer(t):
        if m.group(0).lower().startswith('strait') and not re.search(r'jacket|waist',t[m.start():m.end()+12]): continue
        N.append((u[8:-4],m.group(0),t[max(0,m.start()-170):m.end()+190]))
P('NH hits',len(N)); 
for n in N: P('NH',n[0],'|',n[1],'|',n[2])

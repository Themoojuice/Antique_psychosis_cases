exec(open('/content/wb/hms.py').read())
import pickle,subprocess
if not os.path.exists('/content/h/hms.pkl'):
    rows,meta=run(); pickle.dump((rows,meta),open('/content/h/hms.pkl','wb'))
rows,meta=pickle.load(open('/content/h/hms.pkl','rb'))
n=0; T=[]
for f,p in rows.items():
    for i,cs in p.items():
        d={c:best(v) for c,v in cs.items() if v}
        T.append((f,i,d))
P('pages',len(rows),'rows',len(T),'with complaint',sum('complaint' in d for _,_,d in T),'with name',sum('name' in d for _,_,d in T))
pickle.dump(T,open('/content/h/hms_T.pkl','wb'))
cc=collections.Counter(c for _,_,d in T for c in d); P(cc)
y=collections.Counter()
for f,i,d in T:
    if 'complaint' in d and 'entry' in d: y[(yr(d['entry'][0]) or 0)//10*10]+=1
P('by decade',sorted(y.items()))
W=re.compile(r"insan|mani[ac]|\bmania|lunac|lunat|\bmad|melanch|melenc|deliri|\bd\.?\s?t\.?s?\b|dement|mental|hypochon|epilep|hyster|\bfits?\b|convuls|nerv|soften|general paral|g\.?p\.?i|suicid|throat|alcohol|inebri|drunk|imbec|idiot|catalep|hallucin|delusion|brain|cerebr|neurasth|shell|nostalg|home\s?sick|sun\s?stroke|chorea|temulen|excite|depress|hysteric|trance|stupor|catat|paranoi|wander|intemper",re.I)
cp=collections.Counter()
for f,i,d in T:
    if 'complaint' in d and W.search(d['complaint'][0]): cp[d['complaint'][0].lower()]+=1
P('distinct psych-like complaints',len(cp),'total',sum(cp.values()))
P(cp.most_common(400))
P(subprocess.run('tail -1 /content/glob.log; du -sh /content/glob',shell=True,capture_output=True,text=True).stdout)
P('HMSEND')

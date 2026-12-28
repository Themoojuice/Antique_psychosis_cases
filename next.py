exec(open('/content/wb/hms.py').read())
import pickle,subprocess
T=pickle.load(open('/content/h/hms_T.pkl','rb')); rows,meta=pickle.load(open('/content/h/hms.pkl','rb'))
g=lambda d,c: d[c][0] if c in d else ''
D=collections.Counter(g(d,'disposed').lower() for _,_,d in T); P('disposed',D.most_common(60))
AS=re.compile(r"asyl|lunat|insan|hanwell|colney|bedlam|bethl|beth\w*m hosp|hoxton|peckham|mad\s?house|bow road|observation|barming|banstead|cane hill|claybury|bexley|napsbury|caterham|leavesden|wandsworth asy|mental|deranged|crazy|out of his mind|idiot",re.I)
W=re.compile(r"insan|\bmani[ac]|\bmania|lunac|lunat|\bmad\b|melanch|melenc|melonch|deliri|\bd\.?\s?t\b|dement|\bmental|hypochondria[sc]?\b|hypochondriasis|hypochon|epilep|hyster(?!ec)|\bfits?\b|convuls|nervous|soften|general par[ae]|g\.?\s?p\.?\s?i\b|suicid|cut\s?throat|self.?inflict|alcohol|inebri|drunk|imbec|idiot|catalep|hallucin|delusion|brain|cerebr|neurasth|shell.?shock|nostalg|home\s?sick|sun\s?stroke|chorea|temulen|excite|mental dep|depression|trance|stupor|catat|paranoi|wander|intemper|e potu|a potu|loss of memory|amnesi|confus|psycho|neuros|malinger|feign|pretend|sham",re.I)
X=re.compile(r"depressed|depression of|fracture with dep",re.I)
keep=[]
for f,i,d in T:
    c=g(d,'complaint'); a=' '.join(g(d,k) for k in ('disposed','ship','name','quality','from','port'))
    w=bool(W.search(c)) and not (X.search(c) and not re.search('mental|melanch|insan',c,re.I)); s=bool(AS.search(a)) or bool(AS.search(c))
    if w or s: keep.append((f,i,meta[f][0],{k:v[0] for k,v in d.items()},{k:v[1:] for k,v in d.items() if k in ('complaint','disposed','name')},int(s)))
P('kept',len(keep),'asylum-ish',sum(k[-1] for k in keep)); P([ (k[3].get('complaint'),k[3].get('disposed'),k[3].get('ship'),k[3].get('entry')) for k in keep if k[-1]][:150])
Y=collections.Counter(); YA=collections.Counter()
for f,i,d in T:
    y=yr(g(d,'entry')); Y[y]+=1
ship('hmskeep',keep); ship('hmsyears',sorted((str(a),b) for a,b in Y.items()))
P(subprocess.run('tail -1 /content/glob.log',shell=True,capture_output=True,text=True).stdout)
P('HMS2END')

exec(open('/content/wb/lib.py').read())
R=json.load(open('/content/h/dnz.json'))
MAD=re.compile(r"\b(?:became|become|becoming|went|gone|going|go|turned|raving|driven|drove (?:him|her|them)|stark|quite|half) (?:\w+ )?(?:insane|mad|crazy|demented)|\binsane\b|\binsanity\b|\blunatic\b|\bmaniac\b|\bmaniacal\b|\bderange[dm]\w*|out of (?:his|her|their) (?:mind|senses)|lost (?:his|her|their) (?:reason|senses)|unsound mind|delirium tremens|(?:religious|puerperal|homicidal|acute|violent) mania|hallucinat\w+|melancholia|demented|unhinged|\bran? am[ou]c?k|running am[ou]c?k|aberration of mind|mental aberration|\bdelusions?\b",re.I)
SHIP=re.compile(r"\b(?:ship|ship's|barque|bark|brig|brigantine|schooner|steamer|steamship|vessel|voyage|passage|on board|aboard|captain|capt|crew|sailor|sailors|seaman|seamen|mate|steward|cook|passengers?|immigrants?|emigrants?|stowaway|landed|arrived|overboard|cabin|forecastle|fo'c'sle|deck|sea|whaler|cutter|boatswain|bo'sun|fireman|irons|surgeon[ -]superintendent|latitude|lat)\b",re.I)
FIG=re.compile(r"asylum for the insane|insane asylum|hospital for the insane",re.I)
def sh(s): w=re.findall(r'[a-z]{3,}',s.lower()); return {' '.join(w[i:i+4]) for i in range(len(w)-3)}
out=[]
for x in R:
    t=x.get('fulltext') or ''; t=re.sub(r'\s+',' ',t); d=str((x.get('date') or [''])[0])[:10]
    if d[:4]>'1922' or not t: continue
    last=-10**9; n=0
    for m in MAD.finditer(t):
        if m.start()-last<450 or n>=4: continue
        w=t[max(0,m.start()-300):m.end()+300]; k=len({z.lower() for z in SHIP.findall(w)})
        if k<3: continue
        last=m.start(); n+=1
        out.append(dict(id=x['id'],d=d,t=x['title'],u=x.get('landing_url'),w=t[max(0,m.start()-330):m.end()+380],k=k,m=m.group(0)))
print('windows',len(out),'articles',len({o['id'] for o in out}))
out.sort(key=lambda o:(o['d'])); keep=[]; idx=collections.defaultdict(set); sets=[]
for o in out:
    s=sh(o['w']); c=collections.Counter()
    for g in s:
        for j in idx[g]: c[j]+=1
    b=c.most_common(1)
    if b and b[0][1]>=max(6,0.18*min(len(s),len(sets[b[0][0]]))): keep[b[0][0]].setdefault('dup',[]).append((o['d'],o['u'])); 
    else:
        j=len(keep); keep.append(o); sets.append(s)
        for g in s: idx[g].add(j)
print('unique stories',len(keep)); print(collections.Counter(o['m'].lower() for o in keep).most_common(40)); print(collections.Counter(o['d'][:3] for o in keep))
json.dump(keep,open('/content/h/dnz_keep.json','w'),ensure_ascii=False)

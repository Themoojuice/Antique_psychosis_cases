# ranks the Dutch East India Company hits: people on ships first, copies of the same letter folded together
exec(open('/content/wb/lib.py').read())
H=json.load(open('/content/h/glob_strong.json'))
DROP=re.compile(r'^(mania|m[iyj]{1,2}mer|[sz]wa[ae]rmoe|droefgee|her[sz]{1,2}en|har[sz]{1,2}en)',re.I)
SEA=re.compile(r"\b(schip\w*|scheep\w*|aan boo?rd?t?|boo?rt|matroo\w*|bootsg\w*|bosschiet\w*|bosschijt\w*|stuurma\w*|stierma\w*|onderstuur\w*|opperstuur\w*|schipper\w*|sieken?troost\w*|bod[eo]m|zeer?e?ijs|fluijt\w*|konstap\w*|constap\w*|botteli\w*|kajuit\w*|quartierme\w*|uijtgevaren|uytgevaren|overboo?r[dt]|kok|coc?q|jonge[n]?|zeevar\w*|varend\w*|chirurg\w*|derdewaa?k|zee|hooploper|oploper|adelborst|soldaa?e?[dt]\w*|corporaal|sergeant|seylmaker|timmerman)\b",re.I)
ACT=re.compile(r"\b(hosp\w*|zieken?hui\w*|sieken?hui\w*|opgeslo\w*|vast ?ge[sz]\w*|geboei\w*|boeij\w*|ketting\w*|gesprongen|spron\w*|verdron\w*|overleden|gestorven|repatri\w*|patria|nederl\w*|vaderl\w*|gaaljoot|krankbe\w*|gevange\w*|gequetst|gequest|vermoord|gestoken|geslagen|mes|dood|doot|gecureert|genesen|hersteld|raserije|ontslagen|afgezet)\b",re.I)
def norm(s): 
    s=re.sub(r'[^a-z ]',' ',s.lower().replace('ij','y').replace('ck','k').replace('gh','g')); s=re.sub(r'(.)\1',r'\1',s); return {w[:7] for w in s.split() if len(w)>4}
R=[]
for inv,pg,w,o,n,c in H:
    if DROP.match(w): continue
    i=c.lower().find(w.lower(),380); i=i if i>0 else 440
    a=c[max(0,i-230):i+260]; s=len({x.lower()[:6] for x in SEA.findall(a)}); t=len({x.lower()[:6] for x in ACT.findall(a)})
    R.append((s*2+t,s,t,inv,pg,w,c[max(0,i-210):i+240],norm(a)))
R.sort(key=lambda r:-r[0]); K=[]
for r in R:
    if r[1]<1: continue
    for k in K:
        z=k[0][7]; j=len(z&r[7])/max(1,len(z|r[7]))
        if j>0.42: k[1].append(r[3]); break
    else: K.append([r,[]])
P('ranked',len(R),'with a seafaring word',sum(1 for r in R if r[1]>=1),'separate stories',len(K),collections.Counter(k[0][0] for k in K).most_common(12))
json.dump([[k[0][0],k[0][3],k[0][4],k[0][5],k[0][6],k[1]] for k in K],open('/content/h/glob_ranked.json','w'),ensure_ascii=False)
for n,k in enumerate(K[:130]):
    r=k[0]; P(f'[{n}] {r[3]} {r[4][-9:]} x{len(k[1])+1} {r[6]}')

exec(open('/content/wb/lib.py').read())
H=json.load(open('/content/h/glob_hits.json')); P('all',len(H))
ST=re.compile(r"^([ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|u[iyj]{1,2}[td]{1,2}[sz]{1,2}inn|dol[sz]{1,2}in|dolh|on[td][sz]inn|ra{1,2}[sz]ern|r[ae]{1,2}[sz]en[dt] (mens|kerel|dol|geworden)|(ph|f)ren[ei]|m[ea]l[ae]n[ck]|(gek|geck|dol|mal|ra[sz]en[dt]) ge|deliri|delireer|[iyj]{1,2}lhoof|[iyj]{0,2}lhoof|verstand|berooft|beroofd|gekrenk|her[sz]{1,2}en|har[sz]{1,2}en|[sz]innen|[sz]wa[ae]rmoe|droefgee|insan|lunat|m[iyj]{1,2}mer|mania)",re.I)
LIFE=re.compile(r"\b(schip\w*|scheep\w*|boo?r[dt]|matroo\w*|bootsg\w*|bosschiet\w*|stuurma\w*|stierma\w*|schipper\w*|sieken?troost\w*|bod[eo]m|zeer?e?ijs|fluijt\w*|konstap\w*|constap\w*|botteli\w*|kajuit\w*|quartierme\w*|adelborst|zeevar\w*|uijtgevaren|uytgevaren|overboo?r[dt]|soldaa?e?[dt]\w*|korporaal|corporaal|bosschieter|oploper|kok|coc?q|jonge[n]?|chirurg\w*|derdewaa?k|onderstuur\w*|zee)\b",re.I)
rows=[]
import collections
C=collections.Counter(); D=collections.Counter()
for inv,pg,w,o,k,c in H:
    if not ST.match(w): continue
    near=c[250:760]; n=len({s.lower() for s in LIFE.findall(near)})
    g=re.sub(r'[^a-z]','',w.lower())[:6]; C[(g,n>=2)]+=1; D[n]+=1
    rows.append((inv,pg,w,o,n,c))
P('strong',len(rows),D.most_common()); P(C.most_common(120))
json.dump(rows,open('/content/h/glob_strong.json','w'),ensure_ascii=False)
# samples of doubtful words
import random; random.seed(3)
for g in ('mimere','mania','zwaarm','swaarm','melanc','ijlhoo','uijtsi','sinnel','kranks','hersse'):
    z=[r for r in rows if re.sub(r'[^a-z]','',r[2].lower()).startswith(g)]
    P('=====',g,len(z))
    for r in random.sample(z,min(6,len(z))): P('  ',r[0],r[4],'|',r[5][330:640])

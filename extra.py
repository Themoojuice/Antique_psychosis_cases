# which scanned handwritten volumes there are, by collection, with page counts and dates
ALL=json.load(open('/content/h/ia_logs.json'))
HW={'newbedfordwhalingmuseumlogbooksandjournals','providencepublicnicholson','newbedfordfreemaritimelogbooksandjournals','nantucket-historical-association','pemlogbooks','marthasvineyardmuseum','essexlogbook','mmmlibrary','newbedfordwhalingmuseummanuscripts','ussconstitutionmuseum'}
MAD=re.compile(r"insan|lunat|derang|craz|madness|\bmad\b|mental|deliri|hallucin|maniac|raving|melanch|\bfits?\b|epilep|suicid|straight jacket|strait",re.I)
SICK=re.compile(r"sick|died|death|irons|flogg|mutin|overboard|fight|desert|drunk|scurvy",re.I)
H=[]
for k,x in ALL.items():
    c=x.get('collection'); c=[c] if isinstance(c,str) else (c or [])
    h=[z for z in c if z in HW]
    if not h: continue
    d=x.get('description') or ''; d=' '.join(d) if isinstance(d,list) else d; d=re.sub(r'<[^>]+>',' ',d)
    t=str(x.get('title')); y=re.findall(r'\b1[6-9]\d\d\b',t+' '+str(x.get('date'))+' '+str(x.get('year')))
    H.append(dict(id=k,title=t,col=h[0],pages=int(x.get('imagecount') or 0),y0=min(y) if y else '',y1=max(z for z in y if z<'1930') if [z for z in y if z<'1930'] else '',note=len(d),mad=bool(MAD.search(d)),sick=len(SICK.findall(d)),d=d))
json.dump(H,open('/content/h/hw.json','w'))
P('handwritten volumes',len(H),'pages',sum(h['pages'] for h in H),'no page count',sum(1 for h in H if not h['pages']))
P(collections.Counter(h['col'] for h in H)); P('decade',sorted(collections.Counter(h['y0'][:3]+'0' for h in H).items()))
P('note length 0-50, 50-300, 300-1000, 1000+',[sum(1 for h in H if a<=h['note']<b) for a,b in ((0,50),(50,300),(300,1000),(1000,10**9))],'mad in note',sum(h['mad'] for h in H))
for col in HW:
    z=[h for h in H if h['col']==col][:3]
    for h in z: P(col[:18],'|',h['id'],'|',h['title'][:110],'|',h['pages'],'|',h['y0'],'|',re.sub(r'\s+',' ',h['d'])[:160])

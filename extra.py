if not os.path.exists('/content/draft_run3.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run3.py > /content/draft_run3.log 2>&1 &',shell=True); time.sleep(12)
P(sh('tail -n 4 /content/draft_run3.log; echo --; grep -h Error /content/draft.log | tail -2 | cut -c1-500; tail -n 3 /content/draft.log | cut -c1-300'))
# every volume in the collections of handwritten logbooks, whatever its title says
if not os.path.exists('/content/h/hw2.json'):
    F='identifier,title,year,date,description,collection,imagecount'
    HW=['newbedfordwhalingmuseumlogbooksandjournals','providencepublicnicholson','newbedfordfreemaritimelogbooksandjournals','nantucket-historical-association','pemlogbooks','marthasvineyardmuseum','essexlogbook','mmmlibrary','newbedfordwhalingmuseummanuscripts','ussconstitutionmuseum']
    ALL={}
    for c in HW:
        cur=None
        while True:
            p={'q':f'collection:{c} AND mediatype:texts','fields':F,'count':5000}
            if cur: p['cursor']=cur
            r,t=G('https://archive.org/services/search/v1/scrape',params=p,timeout=120)
            if isinstance(r,Exception) or r.status_code!=200: P('fail',c,tx(r)); break
            d=r.json()
            for x in d['items']: x['col']=c; ALL.setdefault(x['identifier'],x)
            cur=d.get('cursor')
            if not cur: break
        P(c,len(ALL))
    tr=re.compile(r"irons|flogg|mutin|overboard|\bfight|drunk|refus\w+ duty|sick\w*|\bill\b|died|death|punish|strange|quarrel|knife|attack",re.I)
    md=re.compile(r"insan\w*|lunat\w*|derang\w*|craz\w+|madness|\bmad\b|mental\w*|deliri\w*|hallucin\w*|maniac|raving|melanch\w*|\bfits?\b(?! out| up)|epilep\w*|suicid\w*|straight jacket|nervous\w*",re.I)
    L=[]
    for k,x in ALL.items():
        d=x.get('description') or ''; d=' '.join(d) if isinstance(d,list) else d; d=re.sub(r'<[^>]+>',' ',d); t=re.sub(r'\s+',' ',re.sub(r'[\[\]]','',str(x.get('title')))).strip()
        y=re.findall(r'\b1[6-9]\d\d\b',t+' '+str(x.get('date'))+' '+str(x.get('year')))
        L.append([k,t[:170],x['col'],int(x.get('imagecount') or 0),min(y) if y else '',sorted({m.lower() for m in tr.findall(d)})[:10],sorted({m.lower() for m in md.findall(d)})[:6],len(d)])
    json.dump(L,open('/content/h/hw2.json','w'))
L=json.load(open('/content/h/hw2.json')); P('volumes',len(L),'pages listed',sum(r[3] for r in L),'without a count',sum(1 for r in L if not r[3]),'madness in the note',sum(1 for r in L if r[6]))
ship('hwlist2',L)

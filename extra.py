# every scanned logbook and sea journal on the Internet Archive, with its page count and what the cataloguer said
exec(open('/content/wb/lib.py').read())
F='identifier,title,creator,year,date,description,collection,imagecount,subject,language'
def scrape(q):
    cur=None; D=[]
    while True:
        p={'q':q,'fields':F,'count':5000}
        if cur: p['cursor']=cur
        r,t=G('https://archive.org/services/search/v1/scrape',params=p,timeout=120)
        if isinstance(r,Exception) or r.status_code!=200: P('fail',tx(r)); break
        d=r.json(); D+=d['items']; cur=d.get('cursor')
        if not cur: break
    return D
Q={'logs':'mediatype:texts AND (title:(logbook OR logbooks OR "log book" OR "log of" OR journal OR diary OR journals) OR subject:(logbooks OR "Ships\' logs" OR "Logbooks" OR "whaling logbooks" OR "ship logs")) AND (subject:(whaling OR whalers OR "Seafaring life" OR "Whaling ships" OR "ship logs" OR logbooks OR "Ocean travel" OR "voyages" OR ships) OR title:(whaling OR whaleship OR "bark" OR "brig" OR "schooner" OR "ship" OR voyage OR "U.S.S." OR "USS" OR "H.M.S." OR HMS OR sloop OR frigate))',
'essex':'mediatype:texts AND (identifier:mhm_maritimeheritagemn* OR title:("USS Essex") OR title:("U.S.S. Essex"))'}
ALL={}
for n,q in Q.items():
    d=scrape(q); P(n,len(d))
    for x in d: ALL.setdefault(x['identifier'],x)
json.dump(ALL,open('/content/h/ia_logs.json','w'))
C=collections.Counter()
for x in ALL.values():
    c=x.get('collection'); c=[c] if isinstance(c,str) else (c or [])
    for k in c: C[k]+=1
P(C.most_common(60))
P('essex:'); 
for k,x in sorted(ALL.items()):
    if 'essex' in str(x.get('title')).lower() or 'maritimeheritagemn' in k: P(k,'|',str(x.get('title'))[:110],'|',x.get('imagecount'),'|',str(x.get('date'))[:10])

exec(open('/content/wb/lib.py').read())
# HMS NHS
r,t=G('https://api.github.com/repos/tanc-ahrc/EngagingCrowds/git/trees/HEAD?recursive=1')
try:
    tr=r.json()['tree']; P('HMSTREE',len(tr),[(x['path'],x.get('size')) for x in tr if x['type']=='blob' and (x.get('size',0)>150000 or 'HMS' in x['path'])][:80])
except Exception as e: P('HMSTREE',tx(r))
r,t=G('https://tanc-ahrc.github.io/EngagingCrowds/HMS%20NHS%20Data.html')
P('HMSHTML',re.sub(r'\s+',' ',r.text)[4500:13200])
# globalise dataverse
r,t=G('https://hdl.handle.net/10622/LVXSBW'); host='/'.join(r.url.split('/')[:3]); P('GLOBHOST',r.url,host)
r,t=G(host+'/api/datasets/:persistentId/?persistentId=hdl:10622/LVXSBW')
try:
    d=r.json()['data']['latestVersion']; f=d['files']; P('GLOBFILES',len(f),d.get('license'),[(x['dataFile']['filename'],x['dataFile']['filesize'],x['dataFile']['id'],x.get('directoryLabel')) for x in f[:12]]); 
    c=collections.Counter((x.get('directoryLabel') or '',x['dataFile']['filename'].rsplit('.',1)[-1]) for x in f); P('GLOBDIR',c.most_common(12),'txt bytes',sum(x['dataFile']['filesize'] for x in f if x['dataFile']['filename'].endswith('.txt')))
except Exception as e: P('GLOBAPI',repr(e)[:200],tx(r,1500))
# fromthepage collections
r,t=G('https://fromthepage.com/iiif/collections')
try:
    j=r.json(); cs=j.get('collections') or j.get('members') or []; P('FTP',len(cs),[re.sub(r'\s+',' ',str(c.get('label')))[:70] for c in cs])
except Exception as e: P('FTP',tx(r))
r,t=G('https://nara-national-archives-catalog.s3.amazonaws.com/?list-type=2&prefix=zip/&max-keys=100'); P('NARAZIP',re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)',r.text)[:60])
r,t=G('https://nara-national-archives-catalog.s3.amazonaws.com/?list-type=2&prefix=descriptions/&delimiter=/&max-keys=100'); P('NARADESC',tx(r,1500))
# whalinghistory downloads
r,t=G('https://whalinghistory.org/participate/download/'); P('WHIST',re.findall(r'href="([^"]+\.(?:zip|csv|txt|xlsx))"',r.text))
# LoC phrase
for u in ('https://www.loc.gov/collections/chronicling-america/?dl=page&ops=PHRASE&qs=became+insane+on+the+voyage&searchType=advanced&fo=json&c=5&at=pagination,results','https://www.loc.gov/collections/chronicling-america/?q=%22became+insane+on+the+voyage%22&fo=json&c=5&at=pagination,results&dl=page'):
    r,t=G(u,timeout=90)
    try: j=r.json(); P('LOC',t,j['pagination'].get('of'),json.dumps(j['results'][:2])[:1800])
    except Exception as e: P('LOC',t,tx(r,300))
# IA FTS
for u in ('https://archive.org/services/search/beta/page_production/?service_backend=fts&user_query=insane&hits_per_page=3&page=1','https://archive.org/services/search/v1/scrape?q=logbook&count=100','https://archive.org/services/search/beta/page_production/?service_backend=fts&user_query=%22became+insane+on+the+voyage%22&hits_per_page=5&page=1&aggregations=false&sort=__random'):
    r,t=G(u); 
    try: P('FTS',t,r.status_code,json.dumps(r.json().get('response'))[:1500], json.dumps(r.json())[-800:])
    except Exception: P('FTS',t,tx(r,1500))
print('PROBE3'); done('PROBE3'); print('.'*60000)

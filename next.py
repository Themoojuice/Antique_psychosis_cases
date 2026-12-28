import requests,json,re,time,collections
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'}
S=requests.Session(); S.headers.update(UA)
def G(u,**k):
    t=time.time()
    try:
        r=S.get(u,timeout=k.pop('timeout',40),**k); return r,round(time.time()-t,1)
    except Exception as e: return e,round(time.time()-t,1)
out=[]
def P(*a): out.append(' '.join(str(x) for x in a))
def tx(r,n=300):
    if isinstance(r,Exception): return 'FAIL '+type(r).__name__+' '+str(r)[:160]
    ct=r.headers.get('content-type','')
    b=r.text if any(z in ct for z in ('text','json','xml')) else f'<{len(r.content)} bytes>'
    return f"{r.status_code} {ct[:30]} len {len(r.content)} | "+re.sub(r'\s+',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',b,flags=re.S))[:n]
# 1 HMS NHS page in full with links
r,t=G('https://tanc-ahrc.github.io/EngagingCrowds/HMS%20NHS%20Data.html')
if not isinstance(r,Exception):
    body=re.sub(r'<(script|style)[^>]*>.*?</\1>','',r.text,flags=re.S)
    P('HMSNHS TEXT',re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',body))[:3500]); P('HMSNHS LINKS',re.findall(r'href="([^"]+)"',body))
# 2 globalise
for u in ('https://datasets.iisg.amsterdam/','https://hdl.handle.net/10622/LVXSBW','https://globalise.huygens.knaw.nl/','https://transcriptions.globalise.huygens.knaw.nl/','https://api.github.com/orgs/globalise-huygens/repos?per_page=60','https://zenodo.org/api/records/3906480','https://zenodo.org/api/records?q=globalise%20VOC&size=10','https://www.zoekintranscripties.nl/','https://zoekintranscripties.nl/','https://api.datacite.org/dois?query=globalise+voc+transcriptions&page[size]=10'):
    r,t=G(u); P('GLOB',u,t,tx(r,700))
# 3 NLA
for u in ('https://nla.gov.au/nla.obj-1081385909/findingaid','https://nla.gov.au/nla.obj-733272157/view','https://catalogue.nla.gov.au/?q=AJCP+ADM+101+medical+journals','https://nla.gov.au/nla.obj-733272157/image','https://api.trove.nla.gov.au/v2/result?q=insane&zone=newspaper'):
    r,t=G(u); P('NLA',u,t,tx(r,300))
# 4 PROV
for u in ('https://api.prov.vic.gov.au/search/query?q=series_id:7446&rows=3&wt=json','https://api.prov.vic.gov.au/search/query?q=lunatic%20ship&rows=3&wt=json','https://api.prov.vic.gov.au/search/query?q=%22case%20books%22%20AND%20iiif-manifest:*&rows=5&wt=json','https://api.prov.vic.gov.au/search/query?wt=json&rows=0&q=*'):
    r,t=G(u); P('PROV',u,t,tx(r,900))
# 7 LoC phrase counts
def loc(q,extra=''):
    r,t=G('https://www.loc.gov/collections/chronicling-america/',params={'qs':q,'ops':'PHRASE','fo':'json','c':2,'at':'pagination,results'},timeout=90)
    try: return r.json()['pagination']['of'],t
    except Exception as e: return tx(r,200),t
for q in ('became insane on the voyage','insane sailor','went mad at sea','crazy sailor'): P('LOC',q,loc(q))
# 8 DigitalNZ
r,t=G('https://api.digitalnz.org/records.json?text=%22became%20insane%22+voyage&per_page=5&and[primary_collection][]=Papers%20Past'); P('DNZ',t,tx(r,3500))
# 9 IA FTS
for u in ('https://archive.org/services/search/beta/page_production/?service_backend=fts&user_query=%22became+insane+on+the+voyage%22&hits_per_page=3&page=1&aggregations=false&client_url=https%3A%2F%2Farchive.org%2Fsearch','https://archive.org/services/search/beta/page_production/?user_query=%22became+insane+on+the+voyage%22&sin=TXT&hits_per_page=3'):
    r,t=G(u); P('FTS',t,tx(r,3000))
# 11.. other collections
for k,u in {'qdl':'https://www.qdl.qa/en/search/site/insane%20ship','nbno':'https://api.nb.no/catalog/v1/items?q=%22sindssyg%20ombord%22&searchType=FULL_TEXT_SEARCH&size=3','delpher':'http://jsru.kb.nl/sru/sru?version=1.2&operation=searchRetrieve&x-collection=DDD_artikel&recordSchema=dddx&maximumRecords=2&query=krankzinnig+AND+schip','gallica':'https://gallica.bnf.fr/SRU?operation=searchRetrieve&version=1.2&maximumRecords=2&query=(gallica%20all%20%22alienation%20mentale%20a%20bord%22)','finna':'https://digi.kansalliskirjasto.fi/rest/binding-search/search?offset=0&count=2','ddb':'https://www.deutsche-digitale-bibliothek.de/newspaper','amsterdam':'https://archief.amsterdam/indexen/','naraL':'https://nara-national-archives-catalog.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=50','tanap':'https://databases.tanap.net/cgh/','euro':'https://newspapers.eanadev.org/api/v2/search.json?query=insane&wskey=api2demo','oldweather':'https://www.oldweather.org/','whist':'https://whalinghistory.org/participate/download/','sydneydict':'https://hodhod.example/'}.items():
    if k=='sydneydict': continue
    r,t=G(u); P('OTH',k,t,tx(r,500))
# HF models
r,t=G('https://huggingface.co/api/models?pipeline_tag=image-text-to-text&search=ocr&sort=downloads&direction=-1&limit=40')
try: P('HF ocr',[(m['id'],m.get('downloads'),m.get('createdAt','')[:10]) for m in r.json()])
except Exception as e: P('HF',tx(r))
for s in ('handwriting','handwritten','htr','churro','historical'):
    r,t=G(f'https://huggingface.co/api/models?search={s}&sort=downloads&direction=-1&limit=25')
    try: P('HF',s,[(m['id'],m.get('downloads'),m.get('createdAt','')[:10]) for m in r.json()])
    except Exception: P('HF',s,tx(r))
print('PROBE2\n'+'\n'.join(out)+'\nPROBE2END'+'.'*60000)

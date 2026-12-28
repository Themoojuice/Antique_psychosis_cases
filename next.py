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
def ia(q,rows=0,fl='identifier'):
    r,t=G('https://archive.org/advancedsearch.php',params={'q':q,'rows':rows,'fl[]':fl,'output':'json'}); 
    try: return r.json()['response']
    except Exception: return {'numFound':repr(r)[:80],'docs':[]}
for q in ('collection:providencepublicnicholson','(logbook OR "log book") AND mediatype:texts','(logbook OR "log book") AND mediatype:texts AND (ship OR bark OR brig OR schooner OR whaling)','collection:(phillipslibrary) AND mediatype:texts','creator:"Phillips Library" AND logbook','whaling AND (logbook OR journal) AND mediatype:texts','contributor:"New Bedford Whaling Museum" AND mediatype:texts','contributor:"Nantucket Historical Association" AND mediatype:texts','contributor:"Phillips Library" AND mediatype:texts','contributor:"Peabody Essex Museum" AND mediatype:texts','(asylum OR lunatic) AND ("case book" OR casebook OR "case books") AND mediatype:texts','surgeon AND journal AND (ship OR voyage) AND mediatype:texts AND year:[1700 TO 1900]','"emigrant ship" AND (diary OR journal) AND mediatype:texts'):
    P('IA',ia(q)['numFound'],'|',q)
r,t=G('https://archive.org/advancedsearch.php',params={'q':'(logbook OR "log book") AND mediatype:texts AND (ship OR bark OR brig OR schooner OR whaling)','rows':3000,'fl[]':['identifier','collection','contributor'],'output':'json'})
try:
    d=r.json()['response']['docs']; c=collections.Counter(); k=collections.Counter()
    for x in d:
        for y in (x['collection'] if isinstance(x.get('collection'),list) else [x.get('collection')]): c[y]+=1
        k[str(x.get('contributor'))[:60]]+=1
    P('IA logbook collections',c.most_common(25)); P('IA logbook contributors',k.most_common(20))
except Exception as e: P('IA facet',e)
U={'fts':'https://archive.org/services/search/beta/page_production/?service_backend=fts&user_query=%22became%20insane%20on%20the%20voyage%22&hits_per_page=3&page=1&aggregations=false',
'globalise':'https://datasets.iisg.amsterdam/api/datasets/:persistentId/?persistentId=hdl:10622/LVXSBW',
'hmsnhs':'https://tanc-ahrc.github.io/EngagingCrowds/HMS%20NHS%20Data.html',
'wellcome':'https://api.wellcomecollection.org/catalogue/v2/works?query=ship%20surgeon%20journal&items.locations.locationType=iiif-presentation&pageSize=5',
'oldbailey':'https://www.dhi.ac.uk/api/data/oldbailey_record?text=insane%20ship',
'tas':'https://stors.tas.gov.au/AI/HSD246','tas2':'https://stors.tas.gov.au/HSD246-1-1',
'qsa':'https://www.archivessearch.qld.gov.au/','slsa':'https://guides.slsa.sa.gov.au/Shipping/diaries',
'welsh':'https://newspapers.library.wales/search?query=%22insane%22+sailor+voyage','loc':'https://www.loc.gov/collections/chronicling-america/?q=%22became+insane+on+the+voyage%22&fo=json&c=5',
'pmcocr':'https://ftp.ncbi.nlm.nih.gov/pub/pmc/historical_ocr/','nara':'https://nara-national-archives-catalog.s3.amazonaws.com/?list-type=2&delimiter=/',
'digitalnz':'https://api.digitalnz.org/records.json?text=%22insane%22+voyage+ship&per_page=2','slnsw':'https://transcripts.sl.nsw.gov.au/','passengers':'https://passengers.history.sa.gov.au/',
'carabela':'http://carabela.prhlt.upv.es/','prize':'https://portal.prizepapers.de/','cudl':'https://cudl.lib.cam.ac.uk/collections/longitude','digcomm':'https://www.digitalcommonwealth.org/search.json?q=logbook&per_page=3',
'mystic':'https://research.mysticseaport.org/','btp':'https://www.loc.gov/collections/?fo=json&q=by+the+people+dataset','smith':'https://transcription.si.edu/','fromthepage':'https://fromthepage.com/iiif/collections','bethlem':'https://archives.museumofthemind.org.uk/','eap':'https://eap.bl.uk/','rnfww':'https://royalnavyrecordsww1.rmg.co.uk/'}
def one(kv):
    k,u=kv; r,t=G(u)
    if isinstance(r,Exception): return f'{k} FAIL {t}s {type(r).__name__} {str(r)[:90]}'
    b=r.text if 'text' in r.headers.get('content-type','') or 'json' in r.headers.get('content-type','') or 'xml' in r.headers.get('content-type','') else f'<{len(r.content)} bytes>'
    return f"{k} {r.status_code} {t}s {r.headers.get('content-type','')[:30]} len {len(r.content)} | "+re.sub(r'\s+',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',b,flags=re.S))[:260]
with ThreadPoolExecutor(8) as ex:
    for x in ex.map(one,U.items()): P(x)
print('PROBE1\n'+'\n'.join(out)+'\nPROBE1END')

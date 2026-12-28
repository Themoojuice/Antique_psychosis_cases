exec(open('/content/wb/lib.py').read())
import html
# 1. wider description search in every scanned-logbook collection
F='fl[]=identifier&fl[]=title&fl[]=year&fl[]=date&fl[]=description&fl[]=collection&fl[]=imagecount'
def adv(q,rows=500):
    r,s=G('https://archive.org/advancedsearch.php?'+F+'&output=json',params={'q':q,'rows':rows,'page':1},timeout=90)
    try: d=r.json()['response']; return d['numFound'],d['docs']
    except Exception as e: return -1,[]
COL='collection:(newbedfordwhalingmuseumlogbooksandjournals OR newbedfordfreemaritimelogbooksandjournals OR providencepublicnicholson OR newbedfordwhalingmuseum OR marthasvineyardmuseum OR phillipslibrary OR essexlogbook OR peabodyessexmuseum)'
RX=r'insan|lunat|derang|craz|madness|\bmad\b|mental|deliri|hallucin|maniac|raving|melanch|asylum|\bfits?\b|epilep|tremens|out of his mind|out of his head|strange behav|vision|ghost|supernat|nervous|homesick|suicid|despond|depress'
seen={}
for w in ('insane','insanity','crazy','deranged','derangement','mad','madness','mental','mentally','delirium','delirious','hallucinations','raving','melancholy','asylum','lunatic','fits','fit','epileptic','epilepsy','tremens','"his mind"','"out of his head"','ghost','visions','nervous','homesick','despondent','depressed','depression','suicide','strangely','violent'):
    c,d=adv(COL+f' AND description:({w})')
    P('##',w,c)
    for x in d: seen[x['identifier']]=x
P('volumes',len(seen))
rows=[]
for i,x in seen.items():
    de=x.get('description') or ''; de=' '.join(de) if isinstance(de,list) else de; de=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',de))
    m=[de[max(0,k.start()-130):k.end()+130] for k in re.finditer(RX,de,re.I)]
    co=x.get('collection'); co=co if isinstance(co,str) else ','.join((co or [])[:2])
    rows.append((i,str(x.get('title'))[:170],str(x.get('year') or x.get('date'))[:10],x.get('imagecount'),co,m[:5]))
ship('iadesc',rows)
# 2. Zenodo
for q in ('handwritten text recognition transcriptions archive','VOC transcriptions HTR','ship logbook transcription','notarial archive handwritten transcriptions','ship surgeon journal','seamen diaries transcription','ship journals 18th century dataset','WIC archive transcriptions','slave voyage ship journal transcription','naval logbooks transcription'):
    r,s=G('https://zenodo.org/api/records',params={'q':q,'size':12,'type':'dataset'})
    if isinstance(r,Exception): P(q,r); continue
    P('ZEN',q)
    for h in r.json().get('hits',{}).get('hits',[]): 
        m=h['metadata']; P('   ',h['id'],m.get('publication_date'),m['title'][:120],'|',(m.get('license') or {}).get('id'),'|',sum(f['size'] for f in h.get('files',[]))//1000000,'MB')
# 3. Swedish National Archives machine-read handwriting
for u,p in (('https://data.riksarkivet.se/api/records',{'transcribed_text':'vansinnig','only_digitised_materials':'true','max':3}),('https://data.riksarkivet.se/api/records',{'transcribed_text':'galen matros','max':3}),('https://data.riksarkivet.se/api/search/text',{'q':'vansinnig'}),('https://data.riksarkivet.se/api/records',{'text':'skeppsjournal','max':2})):
    r,s=G(u,params=p); P('SWE',u,p,tx(r,1800))
# 4. others
for u in ('https://transcribe.sro.wa.gov.au/','https://www.wa.gov.au/organisation/state-records-office-of-western-australia','https://kura.aucklandlibraries.govt.nz/digital/api/search/collection/manuscripts/searchterm/shipboard%20diary/maxRecords/3','https://guides.slsa.sa.gov.au/srch.php?q=shipboard+diaries','https://archival.collections.slsa.sa.gov.au/','https://onesearch.slq.qld.gov.au/primaws/rest/pub/pnxs?acTriggered=false&blendFacetsSeparately=false&citationTrailFilterByAvailability=true&disableCache=false&getMore=0&inst=61SLQ_INST&isCDSearch=false&lang=en&limit=5&newspapersActive=false&newspapersSearch=false&offset=0&pcAvailability=false&q=any,contains,shipboard%20diary&qExclude=&qInclude=&rapido=false&refEntryActive=false&rtaLinks=true&scope=SLQ&searchInFulltextUserSelection=false&skipDelivery=Y&sort=rank&tab=All&vid=61SLQ_INST:SLQ','https://www.naval-history.net/OWShips-LogBooksWW1.htm'):
    r,s=G(u); P('OTH',u[:110],s,tx(r,700))
r,s=G('https://www.naval-history.net/OWShips-LogBooksWW1.htm'); L=sorted(set(re.findall(r'href="(OWShips-WW1[^"#]+)"',r.text))); P('naval-history logs',len(L),L[:5])

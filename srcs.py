exec(open('/content/wb/lib.py').read())
import html
U='''SLNSW transcripts|https://transcripts.sl.nsw.gov.au/
SLNSW transcripts search|https://transcripts.sl.nsw.gov.au/search/node/insane
SLNSW digital|https://digital.sl.nsw.gov.au/delivery/DeliveryManagerServlet?dps_pid=IE4421534
SLNSW collection search|https://search.sl.nsw.gov.au/primo-explore/search?query=any,contains,insane%20ship%20diary&vid=SLNSW
SLNSW api|https://collection.sl.nsw.gov.au/search?query=insane
SLQ digital|https://digital.slq.qld.gov.au/
SLQ blogs|https://www.slq.qld.gov.au/blog/shipboard-diaries
SLQ onesearch|https://onesearch.slq.qld.gov.au/
SLV viewer|https://viewer.slv.vic.gov.au/
SLV rosetta|https://rosetta.slv.vic.gov.au/
SLV search|https://find.slv.vic.gov.au/
SLSA diaries transcripts|https://guides.slsa.sa.gov.au/shipboard_diaries
SLSA catalog|https://www.catalog.slsa.sa.gov.au/
SLWA|https://catalogue.slwa.wa.gov.au/
DigiVol|https://volunteer.ala.org.au/
DigiVol search|https://volunteer.ala.org.au/project/list?q=ship+diary
Naval-history logs|https://www.naval-history.net/OWShips-LogBooksWW1.htm
Naval-history sample|https://www.naval-history.net/OWShips-WW1-05-HMS_Goliath.htm
OldWeather|https://www.oldweather.org/
OldWeather S2N|https://s2n.oldweather.org/
marinersandships|https://marinersandships.com.au/
NLW ships|https://www.library.wales/discover-learn/data/open-data
Zenodo api|https://zenodo.org/api/records?q=%22ship+logbook%22+transcription&size=10
Mystic|https://research.mysticseaport.org/indexes/logbooks/
Mystic item|https://research.mysticseaport.org/item/l0011/
Nantucket|https://nha.org/research/nantucket-history/history-topics/
MV Museum|https://mvmuseum.org/collections/logbooks/
USNWC|https://www.usnwcarchives.org/
NLM digital|https://collections.nlm.nih.gov/?f%5Bdrep2.format%5D%5B%5D=Archives+and+manuscripts&q=ship+surgeon+journal
Harvard|https://api.lib.harvard.edu/v2/items.json?q=ship+surgeon+journal+manuscript&limit=3
DPLA|https://dp.la/search?q=ship+surgeon+journal
NYPL|https://digitalcollections.nypl.org/search/index?keywords=ship+log
Huntington|https://hdl.huntington.org/digital/search/searchterm/logbook
Dartmouth|https://collections.dartmouth.edu/archive/
Turnbull tiaki|https://tiaki.natlib.govt.nz/
Natlib NZ|https://natlib.govt.nz/items?text=shipboard+diary
Auckland museum|https://api.aucklandmuseum.com/search/collectionsonline/_search?q=shipboard+diary&size=2
Otago|https://otago.recollect.co.nz/
Hocken|https://hocken.recollect.co.nz/
Te Papa|https://data.tepapa.govt.nz/collection/search?q=ship+log
HathiTrust fts|https://babel.hathitrust.org/cgi/ls?q1=%22ship+surgeon%22+insane&anyall1=phrase&lmt=ft
Gutenberg|https://gutendex.com/books?search=voyage+journal
Goteborg SOIC|https://gupea.ub.gu.se/discover?query=skeppsjournal
Goteborg ostindiska|https://ediffah.org/
Danish arkivalier|https://www.sa.dk/da/
Norw digitalarkivet|https://www.digitalarkivet.no/en/
Swedish riksarkivet api|https://data.riksarkivet.se/api/records?name=skeppsjournal&max=2
Riksarkivet htr|https://sok.riksarkivet.se/?Sokord=vansinnig&EndastDigitaliserat=true&typAvSok=text
BL|https://www.bl.uk/
FIBIS|https://www.fibis.org/
RCS|https://www.rcseng.ac.uk/
Wellcome cat|https://api.wellcomecollection.org/catalogue/v2/works?query=ship%20surgeon%20journal&workType=h,hdig&availabilities=online&pageSize=3
NatArchives UK|https://discovery.nationalarchives.gov.uk/API/search/records?sps.searchQuery=insane%20seaman&sps.resultsPageSize=1
NARA api|https://catalog.archives.gov/api/v2/records/search?q=insane%20seaman&limit=1
Loc bythepeople|https://crowd.loc.gov/datasets/
LoC datasets|https://www.loc.gov/search/?q=by+the+people+dataset&fo=json&c=3
Newberry|https://transcribe.newberry.org/
DIYHistory|https://diyhistory.lib.uiowa.edu/
CharlesDarwin|https://darwin-online.org.uk/
LINCS|https://www.nls.uk/
NLS data|https://data.nls.uk/data/digitised-collections/
NLS medical history of India|https://digital.nls.uk/indiapapers/
Biodiv FieldNotes|https://www.biodiversitylibrary.org/api3?op=PublicationSearch&searchterm=ship+journal&format=json
PeriodPapers|https://www.oldbaileyonline.org/
ProjectCanterbury|http://anglicanhistory.org/
Conv voyages|https://www.freesettlerorfelon.com/
Digital Panopticon|https://www.digitalpanopticon.org/
Papers War Dept|https://wardepartmentpapers.org/
ECCO TCP|https://github.com/textcreationpartnership
Maritime History Archive|https://mha.mun.ca/mha/
Crewlist|https://www.crewlist.org.uk/
1915crew|https://1915crewlists.rmg.co.uk/
Kartverket|https://www.nb.no/'''.split('\n')
def t(l):
    n,u=l.split('|',1); r,s=G(u,timeout=25)
    if isinstance(r,Exception): return f'{n:28s} FAIL {type(r).__name__}'
    ct=r.headers.get('content-type','')[:20]; x=re.sub(r'<(script|style)[^>]*>.*?</\1>','',r.text,flags=re.S) if any(z in ct for z in ('text','json','xml')) else ''
    ti=re.search(r'<title[^>]*>(.*?)</title>',x,re.S); return f'{n:28s} {r.status_code} {len(r.content):8d} {s}s {ct} | '+(re.sub(r"\s+"," ",ti[1])[:90] if ti else re.sub(r'\s+',' ',x)[:160])
with ThreadPoolExecutor(16) as ex:
    for l in ex.map(t,U): P(l)

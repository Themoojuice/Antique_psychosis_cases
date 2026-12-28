exec(open('/content/wb/lib.py').read())
import pathlib, csv
H=pathlib.Path('/content/h'); H.mkdir(exist_ok=True)
# GLOBALISE v2 on dataverse.nl
r,t=G('https://dataverse.nl/api/datasets/:persistentId/?persistentId=doi:10.34894/50ZYWS',timeout=120)
try:
    d=r.json()['data']['latestVersion']; f=d['files']; json.dump(f,open(H/'glob_files.json','w'))
    P('GLOBFILES',len(f),d.get('license'),[(x['dataFile']['filename'],x['dataFile']['filesize'],x['dataFile']['id'],x.get('directoryLabel')) for x in f[:14]])
    c=collections.Counter((x.get('directoryLabel') or '',x['dataFile']['filename'].rsplit('.',1)[-1]) for x in f); P('GLOBDIR',c.most_common(12),'txt bytes',sum(x['dataFile']['filesize'] for x in f if x['dataFile']['filename'].endswith('.txt')))
except Exception as e: P('GLOBAPI',repr(e)[:200],tx(r,1500))
for q in ('globalise','VOC transcriptions','handwritten text recognition transcriptions'):
    r,t=G('https://dataverse.nl/api/search',params={'q':q,'type':'dataset','per_page':25})
    try: P('DVNL',q,[(x['name'][:90],x['global_id']) for x in r.json()['data']['items']])
    except Exception as e: P('DVNL',tx(r))
# HMS NHS data
for n in ('HMS_NHS','HMS_NHS_2'):
    p=H/(n+'.zip')
    if not p.exists():
        r,t=G(f'https://tanc-ahrc.github.io/EngagingCrowds/data/{n}.zip',timeout=300); p.write_bytes(r.content); P(n,r.status_code,len(r.content),t)
    z=zipfile.ZipFile(p); P(n,[(i.filename,i.file_size) for i in z.infolist()][:60])
    for i in z.infolist():
        if i.filename.endswith('.csv') and i.file_size>1000:
            with z.open(i) as fh: 
                L=[next(io.TextIOWrapper(fh,'utf-8',errors='replace')) for _ in range(1)]
            P('   ',i.filename,L[0][:300])
            break
P('PROBE4END')

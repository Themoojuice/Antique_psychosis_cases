exec(open('/content/wb/lib.py').read()); exec(open('/content/wb/vols.py').read())
os.makedirs('/content/jobs',exist_ok=True)
def info(v):
    r,s=G(f'https://archive.org/metadata/{v}',timeout=60)
    try: d=r.json(); return v,int(d['metadata'].get('imagecount') or 0),[f['name'] for f in d['files'] if re.search(r'(_jp2\.(zip|tar)|\.pdf|_images\.zip)$',f['name'])][:4],d['metadata'].get('ppi'),d['metadata'].get('licenseurl') or d['metadata'].get('rights')
    except Exception as e: return v,0,[],str(e)[:80],None
with ThreadPoolExecutor(6) as ex: I=list(ex.map(info,[v[0] for v in V]))
for i in I: P(i)
json.dump({i[0]:i[1] for i in I},open('/content/vol_pages.json','w'))
J=[]
for v,n,*_ in I:
    n=n or 200; J+=[[v,k] for k in range(3,n,10)]
json.dump(J,open('/content/jobs/010_probe.json','w')); P('probe pages',len(J))

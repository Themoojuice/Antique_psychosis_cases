# picks logbooks that nobody has flagged: 34 at random (honest yield) and 20 whose notes mention trouble but not madness
import random
H=json.load(open('/content/h/hw.json'))
def leaves(k):
    n=0
    try:
        d=G(f'https://iiif.archive.org/iiif/{k}/manifest.json',timeout=90)[0].json(); n=len(d.get('items') or (d.get('sequences') or [{}])[0].get('canvases') or [])
    except Exception as e: pass
    if not n:
        try:
            m=G(f'https://archive.org/metadata/{k}',timeout=60)[0].json(); n=int(m['metadata'].get('imagecount') or 0)
            if not n:
                sd=[f['name'] for f in m['files'] if f['name'].endswith('_scandata.xml') or f['name']=='scandata.xml']
                if sd: x=G(f'https://archive.org/download/{k}/'+requests.utils.quote(sd[0]),timeout=60)[0].text; n=len(re.findall('<page ',x))
        except Exception as e: pass
    return n
bad=re.compile(r'account ?book|financial|receipt|\bledger|invoice|letter ?book|acount|bills|papers|records|crew list|autobiograph|correspondence|yacht|port of|scrapbook|recipe|account of|accounts',re.I)
E=[h for h in H if not h['mad'] and '1780'<=h['y0']<='1925' and not bad.search(h['title']) and h['col']!='essexlogbook']
P('eligible',len(E)); rnd=random.Random(28122026); R1=rnd.sample(E,34); ids={h['id'] for h in R1}
tr=re.compile(r"irons|flogg|mutin|overboard|\bfight|drunk|refus\w+ duty|sick\w*|\bill\b|died|death|punish|strange|quarrel|knife|attack",re.I)
E2=sorted([h for h in E if h['id'] not in ids],key=lambda h:-len({m.lower() for m in tr.findall(h['d'])})); R2=E2[:20]
with ThreadPoolExecutor(8) as ex: N=dict(zip([h['id'] for h in R1+R2],ex.map(leaves,[h['id'] for h in R1+R2])))
for tag,R_,fn in (('random',R1,'030_random.json'),('trouble',R2,'031_trouble.json')):
    J=[]
    for h in R_:
        n=N[h['id']] or h['pages'] or 0; J+=[[h['id'],k] for k in range(2,min(n,520))]
        P(tag,'|',h['id'],'|',re.sub(r'[\[\]]','',h['title'])[:90],'|',h['y0'],'|',n,'|',sorted({m.lower() for m in tr.findall(h['d'])})[:8] if tag=='trouble' else '')
    pathlib.Path('/content/jobs/'+fn).write_text(json.dumps(J)); P(tag,'pages',len(J))
json.dump(dict(random=[h['id'] for h in R1],trouble=[h['id'] for h in R2],pages=N),open('/content/h/blind.json','w'))

exec(open('/content/wb/lib.py').read())
K=json.load(open('/content/h/dnz_keep.json')); F={x['id']:re.sub(r'\s+',' ',x.get('fulltext') or '') for x in json.load(open('/content/h/dnz.json'))}
def full(i,a=0,b=6000): 
    o=K[i]; P(f'\n[[{i}]]',o['t'][:60],'|',F[o['id']][a:b])
full(67,2300,3300); full(72,1500,6500)
for i,w in ((223,'queenstown'),(274,'iceberg'),(331,'convict'),(343,'drot'),(12,'muir'),(52,'brig'),(204,'arriv'),(269,'x')):
    t=F[K[i]['id']]; ms=[m.start() for m in re.finditer(w,t)][:6 if i in(12,331) else 3]
    for m in ms: P(f'[[{i}:{w}]]',t[max(0,m-350):m+450])

exec(open('/content/wb/lib.py').read())
K=json.load(open('/content/h/dnz_keep.json')); F={x['id']:re.sub(r'\s+',' ',x.get('fulltext') or '') for x in json.load(open('/content/h/dnz.json'))}
print('OFF',json.dumps([[o['id'],max(0,F[o['id']].find(o['w'][60:160])-60),len(o['w'])] for o in K],separators=(',',':')))

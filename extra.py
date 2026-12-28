import re as _r,collections
P(sh('tail -n 3 /content/reader.log 2>/dev/null | cut -c1-200'))
Y={}
for inv in json.load(open('/content/wb/invs.json')):
    f=f'/content/glob/{inv}.txt'
    if not os.path.exists(f): Y[inv]=None; continue
    b=open(f,encoding='utf-8',errors='replace').read(); c=collections.Counter(int(x) for x in _r.findall(r'(?<![\d])(1[67]\d\d)(?![\d])',b) if 1602<=int(x)<=1800)
    Y[inv]=[c.most_common(5),len(b)]
P(len(Y)); ship('invyears',Y)

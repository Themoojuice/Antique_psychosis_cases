exec(open('/content/wb/lib.py').read())
import base64,gzip,collections
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>')
O=json.load(open('/content/h/zn_hits.json')); seen=set(); K=[]
KEEP=re.compile(r'^(1\.05|2\.01\.28|1\.04\.02|ZA_)')
SEA=re.compile(r"\b(schip\w*|scheep\w*|boo?r[dt]|matroo\w*|bootsg\w*|stuurma\w*|stierma\w*|schipper\w*|zee|varend\w*|soldaa?e?[dt]\w*|compagnie\w*|comp:?s?)\b",re.I)
for o in O:
    if not KEEP.match(o[0]) and len({x.lower() for x in SEA.findall(o[4])})<2: continue
    k=re.sub(r'[^a-z]','',o[4].lower())[300:370]
    if k in seen: continue
    seen.add(k); K.append(o)
print(len(K),collections.Counter(o[0] for o in K)); print([o[1] for o in K[::300]])
n=(len(K)+3)//4
for i in range(4): ship(f'znw{i}',K[i*n:(i+1)*n])

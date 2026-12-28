import json,gzip,base64,re,io,zipfile,time,collections
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
def walk(z):
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if n.lower().endswith('.zip'): yield from walk(io.BytesIO(f.read(n)))
            elif n.lower().endswith('.txt'): yield n,f.read(n)
cl=lambda b:re.sub(r'\s+',' ',b.decode('utf-8','replace').replace('„','').replace('¬','').replace('&amp;','&'))
H=[]; rx=re.compile(r'Lo[sf]{1,2}[n]e[r]|W[a]{1,2}ter ?man')
for n,raw in walk('/content/prod/harvest/west/1.05.05.zip'):
    m=re.search(r'NL-HaNA_([\d.]+)_([^/\\]+?)_(\d{4})\.txt$',n)
    if not m: continue
    t=cl(raw); g=rx.search(t)
    if g: H.append([f'{m[1]}_{m[2]}_{m[3]}',g[0],t[max(0,g.start()-160):g.end()+160]])
print(len(H),collections.Counter(h[1] for h in H).most_common(9))
G=[h for h in H if re.search('Gou[vn]',h[2])]; print(len(G)); ship('govs',G[:260])

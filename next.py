import json,gzip,base64
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
want={w[0] for w in json.load(open('/content/wb/west_unread.json'))}
X=[[r['key'],r['ref'],r['date'],r['where'],r['diagnosis'],r['text']] for r in W if r['key'] in want]; print(len(want),len(X)); ship('westunread',X)

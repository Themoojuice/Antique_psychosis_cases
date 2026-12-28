import json,gzip,re
P=json.loads(gzip.open('/content/shiptest/harvest/logbooks/KWM-378.json.gz').read()); print(type(P),list(P)[:5] if isinstance(P,dict) else P[:1])
Q=P if isinstance(P,dict) else dict(enumerate(P)); Q=Q.get('pages',Q) if isinstance(Q,dict) else Q; Q=Q if isinstance(Q,dict) else dict(enumerate(Q))
for k in list(Q)[:4]+list(Q)[60:62]: print(k,'|',str(Q[k])[:500])

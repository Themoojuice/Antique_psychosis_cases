import json,gzip,re,csv,os
S={r['id']:[int(r['flagged'] or 0),r['pages'],r['title'][:60]] for r in csv.DictReader(open('/content/shiptest/data/logbooks.csv',encoding='utf-8')) if r['read_on']}
print('READ IN THE TEST',json.dumps(S))
P=json.loads(gzip.open('/content/shiptest/harvest/logbooks/KWM-378.json.gz').read()); P=P.get('pages',P) if isinstance(P,dict) else P
it=P.items() if isinstance(P,dict) else enumerate(P)
for k,t in it:
    t=t if isinstance(t,str) else json.dumps(t)
    for m in re.finditer(r'G[oa]m[eoi][zs]|4th mate|fourth mate|4 mate|Annab|Anab|Loand|May 2[5-9]|Sept?\.? ?2[4-9]|Oct\.? ?[1-5]\b|crazy|out of his|witch|consul',t,re.I): print(k,'|',re.sub(r'\s+',' ',t[max(0,m.start()-120):m.end()+260]))

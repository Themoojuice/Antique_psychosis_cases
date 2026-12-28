import re
t=open('/content/ftp/32182457.txt',errors='replace').read(); t=re.sub(r'\s+',' ',t)
print(len(t)); print('HEAD',t[:700])
s=t[41000:112000]
D=re.split(r'(?=\b(?:Sunday |Monday |Tuesday |Tusday |Wednesday |Thursday |Friday |Saturday )?(?:April|May|June|July|August) \d{1,2}(?:st|nd|rd|th)?\b)',s)
K=re.compile(r"daniel|do[ck]t[eo]r|\bhe\b|\bhis\b|\bhim\b|sick|operation|hospital|consul|crazy|mind",re.I)
for d in D:
    S=re.split(r'(?<=[.!?]) +| (?=I (?:have|had|am|was|thought|hope)\b)',d); k=[x for x in S if K.search(x)]
    if k: print('>>',d[:22],'|',' / '.join(k)[:1500])

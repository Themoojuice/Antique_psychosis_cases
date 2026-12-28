# whole stretches around known cases, so each can be followed to its end
import json,pathlib
J=[]
def add(v,a,b): J.extend([v,n] for n in range(a,b))
add('falconbarkofnewb00falc',55,130); add('benjamincummings00benj_0',60,130); add('presidentbarkofn00pres',84,100); add('atlasshipofnewyo00atla',270,310); add('richmondbarkofne00rich',38,75); add('lancerbarkofnewb00lanc',120,200)
add('vcharleswmorgans00char',20,34); add('pioneerbarkofnew00pion_0',60,90); add('stellabarkofnewb00stel_0',165,200)
pathlib.Path('/content/jobs/005_cases.json').write_text(json.dumps(J)); print('asked for',len(J))

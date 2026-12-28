import json,pathlib
J=[]
def add(v,a,b,s=1): J.extend([v,n] for n in range(a,b,s))
add('mhm_maritimeheritagemn_31',120,260,2); add('35final',100,320,2)
pathlib.Path('/content/jobs/006_essex.json').write_text(json.dumps(J)); print('asked for',len(J))

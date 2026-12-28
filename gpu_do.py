import re,os
for v,ns in [('ODHS-1145',[60,61,67,68,99,100,101,102,103,113,114,115])]:
    for n in ns:
        f=f'/content/read/{v}/{n:04d}.txt'
        if os.path.exists(f): print(f'== {v} n{n}',re.sub(r'\s+',' ',open(f,encoding='utf-8',errors='replace').read())[:2600])

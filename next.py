import re
def T(i): return re.sub(r'\s+',' ',open(f'/content/ftp/{i}.txt',errors='replace').read())
def near(i,w,a=900,b=900,n=3):
    t=T(i); k=0
    for m in re.finditer(w,t):
        print(f'[{i}:{w}] ...',t[max(0,m.start()-a):m.end()+b]); print(); k+=1
        if k>=n: break
t=T(32182457); i=t.find('Daniel seems a a little better every day'); print('BEARD',t[i-200:i+2600]); j=t.find('expecting to see a crazy man'); print('BEARD2',t[j-600:j+500]); print()
near(32235394,'straight jacket',2600,1500); near(32235394,'Kanaka',300,300,12)
near(32120285,'taken with fits',2500,900,1); print(T(32120285)[:500]); print()
near(25006214,'Poor Robinson',2600,1800,1); print(T(25006214)[:300])
near(54157,'The second mate below sick',300,300,4)
near(35127,'He is quite insane',500,300,1); near(35127,'partial epilepsy',200,900,1)
for i in (32192262,32192258): print(i,T(i)[:5200] if i==32192262 else T(i)[:1200]); print()

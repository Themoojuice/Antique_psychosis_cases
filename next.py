exec(open('/content/wb/lib.py').read())
T=json.load(open('/content/h/slsa.json')); D={}
for b,ti,su,u,t in T: D.setdefault(u.split('/')[-1],(b,ti,su,u,re.sub(r'\s+',' ',t)))
def grep(k,pat,w=260,cap=40,a=0,z=None):
    for f,(b,ti,su,u,t) in D.items():
        if k.lower() not in (f+ti).lower(): continue
        n=0; last=-9999
        for m in re.finditer(pat,t,re.I):
            if m.start()-last<w: continue
            last=m.start(); n+=1
            if n<=cap: print('@',f[:34],f'{100*m.start()/len(t):.1f}%','|',t[max(0,m.start()-w):m.end()+w])
for f,v in D.items(): print(f,'|',v[1][:60],'|',v[2][:260],'|',v[3])
grep('Log book',r'insane|capt\w*\.? (is |was |still |very |much |no |a little )?(sick|better|worse|ill|died|dead|recover)',200)
grep('Hooghly',r'perrin|nixon|out of her mind',420); grep('passage to South',r'perrin|nixon',420); grep('8683',r'perrin|nixon',420)
grep('Richards',r'mr\.? james|insan|treweek',220)
grep('Hardy',r'steward',200,12)
grep('Madden',r'graves',200,14)
grep('Pickering',r'derang|insane|strait|the woman|poor woman|lunatic',330)
grep('Melville',r'quite mad|delirium|admella',420,8)

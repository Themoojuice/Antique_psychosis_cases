exec(open('/content/wb/lib.py').read())
T=json.load(open('/content/h/slsa.json')); D={}
for b,ti,su,u,t in T: D.setdefault(u.split('/')[-1],(b,ti,su,u,re.sub(r'\s+',' ',t)))
def span(k,pat,before,after,which=0):
    for f,(b,ti,su,u,t) in D.items():
        if k not in f: continue
        M=list(re.finditer(pat,t))
        if M: m=M[which]; print('@@',f,'|',t[max(0,m.start()-before):m.end()+after]); print()
span('SouthAustralian_Log','Second mate2 attending the Captain',300,6500)
span('SouthAustralian_Log',r'Captain sick and insane at times',2600,50)
span('Hardy_diary_1838',r'begin to think the Steward is mad',1500,900)
span('Hardy_diary_1838',r'[Ss]teward',700,300,-1)
span('PRG119_48_2',r'nearly mad',900,300)
span('Pickering',r'supposed to be deranged',600,1000)
span('Pickering',r'too dangerous to be at large',100,300)
span('Pickering',r'The deranged woman attempted',50,3500)
for f,(b,ti,su,u,t) in D.items():
    if 'Pickering' in f:
        for m in re.finditer(r'\b(five children|that woman|the woman|poor creature|mad woman|asylum|irons)\b',t): print('  ',f'{100*m.start()/len(t):.1f}%',t[max(0,m.start()-120):m.end()+160])
    if 'Melville' in f:
        for m in re.finditer(r'Admella|quite mad|delirium',t): print('  M',f[:10],f'{100*m.start()/len(t):.1f}%',t[max(0,m.start()-300):m.end()+300])
    if 'BRG42_9' in f:
        for m in list(re.finditer(r'Calnan|Captn? Martin|Captain Martin',t))[:6]: print('  B',f'{100*m.start()/len(t):.1f}%',t[max(0,m.start()-200):m.end()+260])
    if 'Richards' in f:
        for m in re.finditer(r'Mrs?\.? James',t):
            if re.search(r'insan|rage|mad|strait|irons|rav|fit',t[m.start()-100:m.end()+200],re.I): print('  R',f'{100*m.start()/len(t):.1f}%',t[max(0,m.start()-160):m.end()+220])

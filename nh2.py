exec(open('/content/wb/lib.py').read())
import glob
RX=re.compile(r"\binsan|\blunat|\bmental|\bderanged|\bmadness|\bdelusion|\bmelanchol|\bhallucin|\bneurasthen|shell ?shock|nervous (break|debil|prost)|\bunsound mind|\bdelirium|\bdelirious|\bepilep|straight ?jacket|\braving\b|\bpadded|temporar\w* insan|suicid",re.I)
N=[]
for p in sorted(glob.glob('/content/nh/*')):
    t=open(p,encoding='utf-8').read(); u=os.path.basename(p)[8:-4]
    ds=[(m.start(),m.group(0)) for m in re.finditer(r'\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) 19[12]\d\b',t)]
    import bisect; pos=[a for a,_ in ds]
    for m in RX.finditer(t):
        i=bisect.bisect_right(pos,m.start())-1; d=ds[i][1] if i>=0 else ''
        c=t[max(0,m.start()-150):m.end()+170]
        if re.search(r'polite way of|Wikipedia|Deolali|doolal',c): continue
        im=[z.group(0) for z in re.finditer(r'https?://\S+?\.jpg',t[max(0,m.start()-3000):m.start()])]
        N.append((u,d,m.group(0),re.sub(r'\( ?https?://\S+?\.jpg ?\)|[0-9a-f]{24}:','',c),im[-1] if im else ''))
P('NH2',len(N)); 
for n in N: P(n[0],'|',n[1],'|',n[2],'|',n[3])

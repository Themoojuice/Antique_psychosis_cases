# longer passages around the best Dutch stories, and every mention of a few names
import glob as _g,re,subprocess
def page_text(pid,a,b):
    inv=re.search(r'1\.04\.02_(\w+?)_\d{4}$',pid)[1]; f=f'/content/glob/{inv}.txt'
    if not os.path.exists(f):
        c=[x for x in _g.glob('/content/glob/*') if re.search(r'(^|[_/])'+inv+r'(\D|$)',os.path.basename(x))]; f=c[0] if c else None
    if not f: return 'NO FILE '+inv
    t=open(f,encoding='utf-8',errors='replace').read(); k=t.find(pid)
    if k<0: return 'NO PAGE'
    return re.sub(r'\s+',' ',re.sub(r'#\+ ---|„|¬|#\+','',t[max(0,k-a):k+b]))
W={'cape hospital A':('NL-HaNA_1.04.02_4073_0219',6500,5000),'cape hospital B':('NL-HaNA_1.04.02_10916_0405',4500,5500),'Vroom own words':('NL-HaNA_1.04.02_2654_1111',4500,3500),'clergyman 1704':('NL-HaNA_1.04.02_1686_0507',5500,6000),
   'Pereboom':('NL-HaNA_1.04.02_9361_0116',6500,2500),'feigned 1781':('NL-HaNA_1.04.02_3615_0100',4500,3500),'Koopman':('NL-HaNA_1.04.02_2663_1076',500,5500),'Piperius':('NL-HaNA_1.04.02_1094_0192',500,4500),
   'opium':('NL-HaNA_1.04.02_4196_0453',4500,3500),'storm 1629':('NL-HaNA_1.04.02_1101_1083',2500,3500),'Wanke':('NL-HaNA_1.04.02_3168_0330',1500,5000),'Koeckebacker':('NL-HaNA_1.04.02_9292_0082',1500,2500),'Heijnse':('NL-HaNA_1.04.02_3340_0781',1500,3000)}
R={k:page_text(*v) for k,v in W.items()}
def names(p,n=40,a=350,b=550):
    r=subprocess.run(['rg','-o','-i','-b','--no-unicode','--no-heading','--no-line-number','-g','*.txt','-e',p,'/content/glob'],capture_output=True).stdout.decode('utf-8','replace'); out=[]; last=('',-9999)
    for l in r.split('\n'):
        m=re.match(r'^(.*?\.txt):(\d+):(.*)$',l)
        if not m: continue
        f,o=m[1],int(m[2])
        if f==last[0] and o-last[1]<900: continue
        last=(f,o); d=open(f,'rb').read(); pg=re.findall(rb'NL-HaNA_1\.04\.02_\w+?_\d{4}',d[max(0,o-9000):o]); out.append([pg[-1].decode() if pg else f,m[3],re.sub(r'\s+',' ',d[max(0,o-a):o+b].decode('utf-8','replace'))])
        if len(out)>=n: break
    return out
N={'kinloch':names(r'kin[ -]?lo[cg]?[ckg]h?\b',60),'harsman':names(r'\b(harsman|aarsman|haarsman)\b',40,250,350),'minjer':names(r'\bminjer\b',14,200,350),'piperius':names(r'\bpiperi[uv]s\b',14,300,500)}
P({k:len(v) for k,v in R.items()},{k:len(v) for k,v in N.items()})
ship('wide',R); ship('names',N)

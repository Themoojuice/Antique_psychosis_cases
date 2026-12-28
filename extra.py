import re,glob,json,os,pathlib
D=None
for p in ('/content/h/ia_logs.json','/content/h/hw.json'):
    if os.path.exists(p): D=json.load(open(p)); print(p,len(D)); break
W=re.compile(r"craz|insan|derang|lunat|mental|nervous|fits?\b|delir|mad\b|melanch|strange",re.I)
if D is None:
    import urllib.request
    D={}
for v in ('ODHS-877','abbiebradfordsch00abbi_0','atlasshipofnewyo00atla','fenelonshipofnew00fene','logbookofkathlee1871kath','palmettobarkofne00palm_0','odhs-97','stellabarkofnewb00stel','mhm_maritimeheritagemn_24','KWM-378'):
    x=D.get(v) if isinstance(D,dict) else None
    if not x:
        try: x=json.load(urllib.request.urlopen(f'https://archive.org/metadata/{v}/metadata',timeout=60))['result']
        except Exception as e: print(v,e); continue
    d=x.get('description'); d=' '.join(d) if isinstance(d,list) else str(d); print('##',v,len(d)); last=-999
    for m in W.finditer(d):
        if m.start()-last<250: continue
        last=m.start(); print('   ...'+re.sub(r'\s+',' ',d[max(0,m.start()-250):m.end()+250]))
def grep(v,pat,w=200,a=0,b=9999):
    for f in sorted(glob.glob(f'/content/read/{v}/*.txt')):
        k=int(f[-8:-4])
        if not a<=k<b: continue
        x=re.sub(r'\s+',' ',open(f).read()); last=-999
        for m in re.finditer(pat,x,re.I):
            if m.start()-last<w: continue
            last=m.start(); print(f'{v[:16]} n{k}: ...'+x[max(0,m.start()-w):m.end()+w])
print('=== kathleen'); grep('logbookofkathlee1871kath',r'Surmon|Surmin|Sermon|confined|not in his|overboard|shut up|irons',220,205,300)
print('=== fenelon'); grep('fenelonshipofnew00fene',r'Mull[ei]n|cooper\b|Sept\w* (the )?19|died',160,130,330)

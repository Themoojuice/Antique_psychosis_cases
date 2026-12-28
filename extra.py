import re,glob,json,os,pathlib,base64,gzip
def ship(n,o):
    b=base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False).encode())).decode(); print(f'<<{n}|{len(b)}|{b}>>',flush=True)
for q in sorted(glob.glob('/content/jobs/*.json')):
    J=json.load(open(q)); print(os.path.basename(q),len(J),'pages,',sum(1 for v,n in J if os.path.exists(f'/content/read/{v}/{int(n):04d}.txt')),'read')
v='palmettobarkofne00palm_0'
for f in sorted(glob.glob(f'/content/read/{v}/*.txt')):
    k=int(f[-8:-4]); x=re.sub(r'\s+',' ',open(f).read())
    if 1<=k<=16 or 108<=k<=134 or 180<=k<=192:
        i=[m.start() for m in re.finditer(r'\bCapt',x)][:3]; print(k,x[:90],'||',' ... '.join(x[max(0,j-40):j+90] for j in i))
if len(glob.glob('/content/read/odhs-97/*.txt'))>345: ship('peirce',{f[-8:-4]:open(f).read() for f in sorted(glob.glob('/content/read/odhs-97/*.txt'))})

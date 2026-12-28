import collections
Q=[json.load(open(f)) for f in sorted(glob.glob('/content/jobs/*.json'))]
for f,J in zip(sorted(glob.glob('/content/jobs/*.json')),Q): print(f.split('/')[-1],len(J),'read',sum(1 for v,n in J if os.path.exists(f'/content/read/{v}/{n:04d}.txt')))
for n in range(2,24):
    p=pathlib.Path(f'/content/read/KWM-542/{n:04d}.txt')
    if p.exists():
        x=re.sub(r'\s+',' ',p.read_text()); print('china',n,'|',x[:90],'|',re.findall(r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b\.?,? ?\d*',x)[:4],re.findall(r'[Ll]ong? ?\S{0,12}|[Ll]at ?\S{0,12}',x)[:4])

import json,subprocess,os,glob,collections,csv
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
J=json.load(open('/content/jobs/005_trouble.json')); print(type(J),len(J),J[0] if isinstance(J,list) else list(J.items())[:1])
V=collections.OrderedDict()
for j in J:
    v,n=(j[0],j[1]) if isinstance(j,(list,tuple)) else (j.get('v'),j.get('n')); V.setdefault(v,[]).append(n)
done={v:len(glob.glob(f'/content/read/{v}/*.txt')) for v in V}
print(len(V)); print([(v,len(p),done[v]) for v,p in V.items()])
print(sh('tail -n 2 /content/reader.log | cut -c1-200; find /content/read -name "*.txt" | wc -l; grep -n "jobs\|glob" /content/wb/reader.py | head -20'))

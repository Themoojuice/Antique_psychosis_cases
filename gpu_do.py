import glob,re,os
V=[d for d in glob.glob('/content/shiptest/harvest/**/journalofadeline1875adel*',recursive=True)+glob.glob('/content/read/journalofadeline1875adel')+glob.glob('/content/read/adelinegibbsbark00adel_1')+glob.glob('/content/shiptest/harvest/**/adelinegibbsbark00adel_1*',recursive=True)]; print(V)
for d in V:
    fs=sorted(glob.glob(d+'/*.txt')) if os.path.isdir(d) else [d]; print(d,len(fs))
    for f in fs:
        t=open(f,encoding='utf-8',errors='replace').read()
        for m in re.finditer(r'G[oa]m[eo][zs]|4th mate|fourth mate|4 mate|Annab|May 2[5-9]',t,re.I): print('  ',os.path.basename(f)[-9:],'|',re.sub(r'\s+',' ',t[max(0,m.start()-160):m.end()+240]))

import zipfile,glob,os
for z in sorted(glob.glob('/content/prod/harvest/west/*.zip')):
    f=zipfile.ZipFile(z); n=f.namelist(); print(os.path.basename(z),os.path.getsize(z)//10**6,'MB',len(n),n[:2],n[len(n)//2:len(n)//2+2])
for d in sorted(glob.glob('/content/prod/harvest/west/*/')):
    k=0
    for r,_,fs in os.walk(d):
        for x in fs[:1]:
            print(r[-60:],x); k+=1
        if k>=2: break

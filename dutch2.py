import subprocess
# WIC, Suriname, Berbice and notarial archives, machine-read by the Dutch National Archives and Noord-Hollands Archief (Zenodo 11209325, CC BY 4.0)
exec(open('/content/wb/lib.py').read())
os.makedirs('/content/zn',exist_ok=True)
Z=['1.05.01.02','1.05.01.01','1.05.02','1.05.03','1.05.05','1.05.06','1.05.21','2.01.28.01','2.01.28.02','NHA Notarial 1617','NHA Notarial 1972','1.04.02 Oost-Indische Testamenten','RHCL 09.009','ZA 13.2']
def dl(z):
    k=f'HTR results {z} TXT.zip'; p=f'/content/zn/{z}.zip'
    if not os.path.exists(p):
        with S.get('https://zenodo.org/api/records/11209325/files/'+requests.utils.quote(k)+'/content',stream=True,timeout=300) as r:
            if r.status_code!=200: return z,r.status_code
            with open(p+'.part','wb') as f:
                for c in r.iter_content(1<<20): f.write(c)
        os.rename(p+'.part',p)
    d=f'/content/znx/{z.replace(" ","_")}'
    if not os.path.exists(d):
        zipfile.ZipFile(p).extractall(d)
    n=sum(len(f) for _,_,f in os.walk(d)); return z,round(os.path.getsize(p)/1e6),n
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(dl,Z): P(r)
P(subprocess.run('find /content/znx -type f | head -5; du -sh /content/znx; df -h /content | tail -1',shell=True,capture_output=True,text=True).stdout)

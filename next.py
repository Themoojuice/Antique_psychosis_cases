exec(open('/content/wb/lib.py').read())
import subprocess,os,re
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
print(sh('tail -n 3 /content/st1.log; ls -la /content/ships 2>/dev/null | head; df -h /content | tail -1'))
os.makedirs('/content/lit',exist_ok=True)
if not sh('which pdftotext').strip(): sh('apt-get -qq install -y poppler-utils')
UA='research script (github.com/Themoojuice/Antique_psychosis_cases)'
for u,f in (('https://www.sidestone.com/openaccess/9789088906527.pdf','ambon2.pdf'),('https://www.sidestone.com/openaccess/9789088905957.pdf','ambon4.pdf')):
    p='/content/lit/'+f
    if not os.path.exists(p) or os.path.getsize(p)<1e6: sh(f'curl -sL -A "{UA}" -o {p} "{u}"')
    print(f,os.path.getsize(p) if os.path.exists(p) else 0)
    if os.path.exists(p) and os.path.getsize(p)>1e6:
        t=p[:-4]+'.txt'
        if not os.path.exists(t): sh(f'pdftotext -layout {p} {t}')
        x=open(t,errors='replace').read(); pages=x.split('\f'); print(len(pages),'pages')
        for pat in (r'Net+[ -]?\n?\s*man+',r'krankzin|krancksin|kranksin|zinne?loos|sinne?loos|ijlhoofd|frenesi',r'\bCau\b'):
            hits=[(i+1,m.group(0),re.sub(r'\s+',' ',pg[max(0,m.start()-160):m.end()+260])) for i,pg in enumerate(pages) for m in re.finditer(pat,pg,re.I)]
            print('==',pat,len(hits))
            for h in hits[:26]: print(h[0],'|',h[2][:430])

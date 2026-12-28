import re as _r,subprocess
P(sh('tail -n 3 /content/reader.log 2>/dev/null | cut -c1-300'))
def names(p,n=40,a=350,b=550,only=None):
    r=subprocess.run(['rg','-o','-i','-b','--no-unicode','--no-heading','--no-line-number','-g',only or '*.txt','-e',p,'/content/glob'],capture_output=True).stdout.decode('utf-8','replace'); out=[]; last=('',-9999)
    for l in r.split('\n'):
        m=_r.match(r'^(.*?\.txt:)?(\d+):(.*)$',l)
        if not m: continue
        f,o=(m[1][:-1] if m[1] else '/content/glob/'+only),int(m[2])
        if f==last[0] and o-last[1]<900: continue
        last=(f,o); d=open(f,'rb').read(); pg=_r.findall(rb'NL-HaNA_1\.04\.02_\w+?_\d{4}',d[max(0,o-9000):o]); out.append([pg[-1].decode() if pg else f,m[3],_r.sub(r'\s+',' ',_r.sub(r'#\+ ---|#\+','',d[max(0,o-a):o+b].decode('utf-8','replace')))])
        if len(out)>=n: break
    return out
N={'voices':names(r'nu doet h\w+ d[ai]t',10,5200,1500),'poeroe':names(r'poer\w* boes\w*k|boesoek',10,900,900),'jan_iman':names(r'\bca[un]w? .{0,40}(krank|cran|sinne|zinne)',12,400,600,'2*.txt'),'lunatic1744':names(r'\bca[un]w?\b.{0,60}kranksin|kranksinnig\w* (onder)?coopman ca',10,400,600)}
P({k:len(v) for k,v in N.items()}); ship('voices',N)

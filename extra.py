P(sh('tail -n 2 /content/draft_run5.log; echo --; tail -n 2 /content/draft.log | cut -c1-260'))
import glob as _g,re as _r,subprocess
def span(inv,a,b,cap=60000):
    t=open(f'/content/glob/{inv}.txt',encoding='utf-8',errors='replace').read(); i=t.find(f'NL-HaNA_1.04.02_{inv}_{a:04d}'); j=t.find(f'NL-HaNA_1.04.02_{inv}_{b:04d}')
    return _r.sub(r'\s+',' ',_r.sub(r'#\+ ---|„|¬|#\+','',t[max(0,i):(j if j>i else i+20000)]))[:cap]
def page_text(pid,a,b):
    inv=_r.search(r'1\.04\.02_(\w+?)_\d{4}$',pid)[1]; f=f'/content/glob/{inv}.txt'
    if not os.path.exists(f): return 'NO FILE '+inv
    t=open(f,encoding='utf-8',errors='replace').read(); k=t.find(pid)
    return 'NO PAGE' if k<0 else _r.sub(r'\s+',' ',_r.sub(r'#\+ ---|„|¬|#\+','',t[max(0,k-a):k+b]))
S={'vuyst A':('9839',272,292),'vuyst B':('10119A',134,150),'vuyst C':('2129',496,516),'dijkman A':('4294',46,72),'dijkman B':('10978',76,86),'louis':('11017',1206,1224),'english lady':('3565',586,612),'calenture':('3915',134,148),
   'ambon A':('2605',138,150),'ambon B':('2605',190,206),'ambon C':('2605',312,330),'sleeping men':('10963',58,70),'canton fever':('9515',288,298),'delagoa':('4104',238,248),'menist':('1496',290,304)}
R={k:span(*v) for k,v in S.items()}
VS=json.load(open('/content/h/voc_stories.json'))
Q={i:page_text(VS[i]['page'],2600,3000) for i in (779,782,973,783,808,889,898,957,976,985,996,1019,1021,1038,1040,1048,1074,1092,1098,1104,1105,1134,1161,1180,1191,1199,1206,1208,1230,1234,681,682,694,742,763,761,846,757,876,941,741,774,810,937,1023,1209,1224,777,778,720)}
def names(p,n=40,a=350,b=550):
    r=subprocess.run(['rg','-o','-i','-b','--no-unicode','--no-heading','--no-line-number','-g','*.txt','-e',p,'/content/glob'],capture_output=True).stdout.decode('utf-8','replace'); out=[]; last=('',-9999)
    for l in r.split('\n'):
        m=_r.match(r'^(.*?\.txt):(\d+):(.*)$',l)
        if not m: continue
        f,o=m[1],int(m[2])
        if f==last[0] and o-last[1]<900: continue
        last=(f,o); d=open(f,'rb').read(); pg=_r.findall(rb'NL-HaNA_1\.04\.02_\w+?_\d{4}',d[max(0,o-9000):o]); out.append([pg[-1].decode() if pg else f,m[3],_r.sub(r'\s+',' ',d[max(0,o-a):o+b].decode('utf-8','replace'))])
        if len(out)>=n: break
    return out
N={'rijmoula':names(r'r[iy]j?mou?la',14,500,700),'bergh':[x for x in names(r'van de[nr] berg?h',400,300,500) if '_4415_' in x[0] or '_441' in x[0]][:30],'vanlier':names(r'boven.{0,30}orangeb?oom.{0,20}rick',4)}
ship('wide3',{**R,**{str(k):v for k,v in Q.items()}}); ship('names3',N)
for f in sorted(_g.glob('/content/h/voc_items_drafts2.json'))+sorted(_g.glob('/content/h/whal*_drafts2.json')): ship(os.path.basename(f)[:-5],json.load(open(f)))

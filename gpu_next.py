exec(open('/content/wb/lib.py').read())
import subprocess
print(subprocess.run('tail -3 /content/dl.log; grep GOT /content/dl.log; du -sh /root/.cache/huggingface 2>/dev/null; df -h /content | tail -1',shell=True,capture_output=True,text=True).stdout)
r,t=G('https://fromthepage.com/iiif/collections'); j=r.json(); cs=j.get('collections') or j.get('members')
K=re.compile(r"Ships' Logs Collection|^Whaling Logs|Charles Carroll|Logbooks, Journals, Manuscripts|Young Australia|William Hamilton diary|Fanny Trundle|Howe journals|Starbuck|^Log books|^Log book$|Balleneros|Grouard|Travel Diaries|Passat Diary|Parma Diary|Oriana Diary|Postboy|Colonial Secretary|Creaghe|Antarctic|John Pentecost|Ships and Ports|Second Grinnell|Hancock|Protector Diary|Early Victoria",re.I)
sel=[c for c in cs if K.search(str(c.get('label')))]
print('selected',len(sel)); json.dump(cs,open('/content/ftp_collections.json','w'))
print(json.dumps(cs[0])[:600])
for c in sel:
    r,t=G(c['@id'])
    try:
        d=r.json(); ms=d.get('manifests') or d.get('members') or []
        print(c['label'][:60],'|',c['@id'],'| works',len(ms),[re.sub(r'\s+',' ',str(m.get('label')))[:60] for m in ms[:6]])
    except Exception as e: print(c['label'],tx(r,200))
m=None
for c in sel:
    if 'Whaling Logs' in c['label'] or "Ships' Logs" in c['label']:
        ms=S.get(c['@id'],timeout=60).json().get('manifests') or []
        if ms: m=ms[0]; break
if m:
    r,t=G(m['@id']); d=r.json(); print(json.dumps(d)[:3500]); 
    cv=d['sequences'][0]['canvases']; print(len(cv),json.dumps(cv[min(5,len(cv)-1)])[:2500])

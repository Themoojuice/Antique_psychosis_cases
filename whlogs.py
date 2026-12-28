exec(open('/content/wb/lib.py').read())
import html
def strip(t): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',t,flags=re.S))))
for q in ('Addison','General Pike','Henry Thompson','Iris','Alfred Gibbs','Solomon Saltus','Cleora','Kathleen','Catharine','AC005351','AV00563'):
    r,t=G('https://whalinghistory.org/',params={'s':q})
    if isinstance(r,Exception): print(q,r); continue
    s=r.text; links=re.findall(r'href="(https?://(?:www\.)?archive\.org/[^"]+)"',s)
    rows=re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S)
    print('=====',q,r.status_code,len(s),'archive links',len(links),'rows',len(rows))
    for w in rows[:60]:
        l=re.findall(r'href="([^"]+)"',w); x=strip(w)[:200]
        if re.search(r'18[3-7]\d',x): print('  ',x,'|',[a for a in l if 'archive.org' in a or 'fromthepage' in a][:3])

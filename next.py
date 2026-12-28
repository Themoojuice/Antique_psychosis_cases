exec(open('/content/wb/lib.py').read())
import subprocess
P(subprocess.run('tail -c 9000 /content/globs.log; echo; tail -25 /content/dnz.log',shell=True,capture_output=True,text=True).stdout)
if not os.path.exists('/content/ftp.log'):
    subprocess.Popen('nohup python /content/wb/ftp.py > /content/ftp.log 2>&1 &',shell=True)
# IA full-text search: see what the error is
for q in ({'service_backend':'fts','user_query':'"became insane on the voyage"','hits_per_page':5,'page':1},{'service_backend':'fts','user_query':'became insane on the voyage','hits_per_page':5,'page':1,'aggregations':'false'}):
    r,t=G('https://archive.org/services/search/beta/page_production/',params=q); 
    try: j=r.json(); P('FTS',r.status_code,t,str(j.get('error'))[:300],str(j.get('response',{}).get('errors'))[:300],str((j.get('response',{}).get('body') or {}).get('hits'))[:1500])
    except Exception as e: P('FTS',tx(r,300))
P('CHKEND')

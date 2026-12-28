# the finished scraper's own Dutch search, run on the text that is already on this machine, to get the exact list of what it will flag
import importlib.util,sys,csv as _c,time as _t
P(sh('tail -n 2 /content/reader.log | cut -c1-200'))
sh('rm -rf /content/prod && mkdir -p /content/prod/harvest /content/prod/coding /content/prod/data && ln -s /content/glob /content/prod/harvest/voc && cp /content/wb/stage/ships_log_scraper.py /content/prod/ && cp /content/wb/stage/read_already.txt /content/prod/coding/')
spec=importlib.util.spec_from_file_location('prod','/content/prod/ships_log_scraper.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
t=_t.time(); rows=M.harvest_voc(); P(len(rows),round(_t.time()-t),'s')
read=M.already_read(); new=[r for r in rows if r['key'] not in read]; P('not read yet',len(new))
ship('vocnew',[[r['key'],r['date'],r['ref'],r['where'],r['diagnosis'],r['text']] for r in new])

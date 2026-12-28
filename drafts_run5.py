import subprocess,time,os
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
H='/content/h/'; open('/content/hold','w').write('1'); sh("pkill -f 'wb/[d]rafts_run[234].py'; pkill -f 'wb/[d]raft.py'; pkill -f 'python /content/wb/[r]eader.py'"); time.sleep(5); sh("pkill -9 -f '[V]LLM::EngineCore'"); time.sleep(5)
r=subprocess.run(f'/content/v/bin/python /content/wb/draft.py {H}cat_items.json {H}voc_items.json {H}whal_items.json > /content/draft.log 2>&1',shell=True)
os.remove('/content/hold'); print('drafting finished',r.returncode,flush=True)
subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True)

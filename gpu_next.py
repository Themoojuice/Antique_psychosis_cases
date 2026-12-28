exec(open("/content/wb/jobs2.py").read())
exec(open("/content/wb/jobs3.py").read())
import subprocess,time,os,json,glob,pathlib
exec(open("/content/wb/lib.py").read())
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
if not sh("pgrep -f 'python /content/wb/[r]eader.py'").strip(): subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True); time.sleep(1); print('started reader')
print(sh('date; grep -h Error /content/reader.log | tail -3 | cut -c1-600; tail -n 4 /content/reader.log | cut -c1-300; nvidia-smi | grep "MiB /"; ls /content/read | wc -l; find /content/read -name "*.txt" | wc -l')[-3000:])
SENT=pathlib.Path('/content/sent.json'); sent=set(json.loads(SENT.read_text())) if SENT.exists() else set()
T={}
for f in sorted(glob.glob('/content/read/*/*.txt')):
    k=f[14:-4]
    if k not in sent: T[k]=open(f).read()
ship('pages',T); sent|=set(T); SENT.write_text(json.dumps(sorted(sent))); print('sent',len(T))

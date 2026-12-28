exec(open("/content/wb/jobs2.py").read())
import subprocess,time,os
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
if not sh("pgrep -f 'python /content/wb/[r]eader.py'").strip(): subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True); time.sleep(1); print('started reader')
print(sh('date; ps -eo pid,ppid,etime,args | grep -v "ps -eo" | grep -E "[b]ench|[r]eader|[V]LLM" | cut -c1-160; echo ---; grep -h Error /content/reader.log | tail -3 | cut -c1-600; tail -n 6 /content/reader.log | cut -c1-300; nvidia-smi | grep MiB; ls /content/read | wc -l; find /content/read -name "*.txt" | wc -l')[-6000:])

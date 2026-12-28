import subprocess,time,os
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
if sh('pgrep -f content/wb/bench.py').strip(): print('stopping my benchmark'); print(sh('ps -o pid,ppid,args -p 18297 | cut -c1-200; bash /content/wb/killbench.sh'))
if not sh("pgrep -f 'python /content/wb/reader.py'").strip(): subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True); time.sleep(1)
print(sh('date; ps -eo pid,ppid,etime,args | grep -v "ps -eo" | grep -E "bench|reader|VLLM" | cut -c1-160; echo ---; grep -h Error /content/reader.log | tail -3 | cut -c1-600; tail -n 6 /content/reader.log | cut -c1-300; nvidia-smi | grep MiB; ls /content/read | wc -l; find /content/read -name "*.txt" | wc -l')[-6000:])

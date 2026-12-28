import subprocess,time,os
R=subprocess.run('pgrep -f reader.py',shell=True,capture_output=True,text=True).stdout.strip()
if not R: subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True); time.sleep(1)
print(subprocess.run('date; grep -h Error /content/reader.log | tail -3 | cut -c1-600; tail -n 6 /content/reader.log | cut -c1-300; nvidia-smi | grep MiB; ls /content/read | wc -l; find /content/read -name "*.txt" | wc -l',shell=True,capture_output=True,text=True).stdout[-6000:])

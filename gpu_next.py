import subprocess,time,os
if not os.path.exists('/content/jobs/020_full.json'): exec(open('/content/wb/jobs1.py').read())
print(subprocess.run('date; grep -h "RESULT lighton" /content/log_*.txt; tail -n 8 /content/reader.log | cut -c1-400; nvidia-smi | grep MiB; ls /content/read | wc -l; find /content/read -name "*.txt" | wc -l',shell=True,capture_output=True,text=True).stdout[-6000:])

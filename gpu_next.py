import subprocess,time,os
print(subprocess.run('date; cat /content/bench2.log; nvidia-smi | grep MiB; top -b -n1 | head -14 | tail -8; for f in /content/log_*.txt; do echo; echo == $f; tail -c 1500 $f; done',shell=True,capture_output=True,text=True).stdout[-9000:])

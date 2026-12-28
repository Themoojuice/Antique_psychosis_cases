import subprocess,time,os
print(subprocess.run('date; ps -eo pid,ppid,etime,args | grep -v "ps -eo" | grep -E "python|vllm|VLLM" | cut -c1-220; echo ---; tail -n 5 /content/reader.log | cut -c1-300; ls -la /content/*.log /content/jobs /content/read | head -40; nvidia-smi | grep MiB',shell=True,capture_output=True,text=True).stdout[-6000:])

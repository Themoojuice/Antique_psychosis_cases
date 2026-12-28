import subprocess,time
open('/content/x.sh','w').write('''pkill -f runbench.sh; pkill -f wb/bench.py; sleep 4; cd /content/bench
timeout 150 /content/v/bin/python /content/wb/bench.py Qwen/Qwen3.5-4B qwen4 > /content/one.log 2>&1
grep -n -i -E "error|exception|cause|not found|No module|requires|unsupported|RESULT" /content/one.log | head -40; echo ----; tail -c 2500 /content/one.log
''')
p=subprocess.run('bash /content/x.sh',shell=True,capture_output=True,text=True); print(p.stdout[-9000:],p.stderr[-500:])

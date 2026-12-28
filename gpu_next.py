import subprocess,time,os
if not os.path.exists('/content/reader.log'):
    open('/content/go.sh','w').write('''while pgrep -f bench.py > /dev/null; do sleep 4; done
/content/v/bin/python /content/wb/bench.py lightonai/LightOnOCR-3-4B lighton 1000 > /content/log_lighton1000.txt 2>&1
sleep 3; nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &
''')
    subprocess.Popen('nohup bash /content/go.sh > /content/go.log 2>&1 &',shell=True)
if not os.path.exists('/content/jobs/010_probe.json'): exec(open('/content/wb/probe.py').read())
print(subprocess.run('date; grep -h RESULT /content/log_*.txt; cat /content/bench2.log | grep -v MiB | tail -5; tail -n 6 /content/reader.log; nvidia-smi | grep MiB; df -h /content | tail -1; nproc; free -g | head -2',shell=True,capture_output=True,text=True).stdout[-6000:])

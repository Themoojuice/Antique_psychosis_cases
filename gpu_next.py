import json,subprocess,os,time,collections
if not os.path.exists('/content/bench/pages.json'):
    json.dump(out,open('/content/bench/pages.json','w')); print('dumped',len(out),collections.Counter(x['col'] for x in out))
if not os.path.exists('/content/bench.log'):
    open('/content/runbench.sh','w').write('''cd /content/bench
for a in "datalab-to/chandra-ocr-2 chandra" "stanford-oval/churro-3B churro" "lightonai/LightOnOCR-3-4B lighton" "Qwen/Qwen3.5-9B qwen9" "Qwen/Qwen3.5-4B qwen4"; do
 echo "START $a"; /content/v/bin/python /content/wb/bench.py $a 2>&1 | grep -v -i "it/s\\|warn" | tail -25; done; echo BENCHDONE''')
    subprocess.Popen('nohup bash /content/runbench.sh > /content/bench.log 2>&1 &',shell=True); time.sleep(5)
print(subprocess.run('grep -E "START|RESULT|Error|error|DONE" /content/bench.log | tail -40; echo ...; tail -c 1500 /content/bench.log; nvidia-smi | grep MiB',shell=True,capture_output=True,text=True).stdout)

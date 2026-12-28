import subprocess,time,os
if not os.path.exists('/content/bench2.log'):
    open('/content/runbench2.sh','w').write('''cd /content/bench
for a in "Qwen/Qwen3.5-9B qwen9" "lightonai/LightOnOCR-3-4B lighton" "datalab-to/chandra-ocr-2 chandra" "Qwen/Qwen3.5-4B qwen4"; do
 set -- $a; echo "START $a"; date; /content/v/bin/python /content/wb/bench.py $a > /content/log_$2.txt 2>&1; grep RESULT /content/log_$2.txt || (echo FAILED $a; grep -E "Error|error" /content/log_$2.txt | tail -5); done; echo BENCHDONE''')
    subprocess.Popen('nohup bash /content/runbench2.sh > /content/bench2.log 2>&1 &',shell=True); time.sleep(2)
print(subprocess.run('cat /content/bench2.log; nvidia-smi | grep MiB; for f in /content/log_*.txt; do echo $f; tail -c 300 $f; done',shell=True,capture_output=True,text=True).stdout[-6000:])

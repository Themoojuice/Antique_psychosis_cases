import subprocess,os
print(subprocess.run("date; tail -c 5000 /content/steps.log; nvidia-smi | grep 'MiB /'; ls -la /content/shiptest/found /content/shiptest/coding/added_by_machine.tsv /content/shiptest/coding/machine_said_no.tsv 2>&1 | tail -20",shell=True,capture_output=True,text=True).stdout)
if os.path.exists('/content/wb/gpu_do.py'): exec(open('/content/wb/gpu_do.py').read())

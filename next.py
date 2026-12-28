import subprocess,time,os
open('/content/y.sh','w').write("pkill -f globrg.py; pkill rg; sleep 1; cd /content/wb; nohup python globrg.py > /content/globrg.log 2>&1 &\n")
if not os.path.exists('/content/globrg.log'): subprocess.run('bash /content/y.sh',shell=True); time.sleep(25)
print(subprocess.run('which rg; cat /content/globrg.log | cut -c1-6000; tail -2 /content/ftp.log; uptime',shell=True,capture_output=True,text=True).stdout)
exec(open('/content/wb/picks.py').read())
exec(open('/content/wb/whlogs.py').read())

import subprocess
print(subprocess.run('cat /content/globrg.log | cut -c1-7000; uptime',shell=True,capture_output=True,text=True).stdout)
exec(open('/content/wb/srcs.py').read())
exec(open('/content/wb/iaq.py').read())

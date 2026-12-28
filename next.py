import subprocess
print(subprocess.run("pkill -f 'glob[s].py'; which rg || (apt-get install -y -qq ripgrep >/dev/null 2>&1; which rg); cd /content/wb && python globrg.py 2>&1 | tail -30; tail -2 /content/ftp.log",shell=True,capture_output=True,text=True).stdout)

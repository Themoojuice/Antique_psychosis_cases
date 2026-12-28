import subprocess
print(subprocess.run('pkill -f globs.py; which rg || (apt-get install -y -qq ripgrep >/dev/null 2>&1; which rg); cd /content/wb && python globrg.py',shell=True,capture_output=True,text=True))

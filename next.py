exec(open('/content/wb/lib.py').read())
import subprocess
P(subprocess.run('grep -v HEAD /content/globs.log | tail -c 7000; echo; grep COL /content/ftp.log; tail -3 /content/ftp.log; ps aux | grep -E "globs|ftp.py" | grep -v grep | wc -l',shell=True,capture_output=True,text=True).stdout); P('CHKEND')

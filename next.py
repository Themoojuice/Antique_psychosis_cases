exec(open('/content/wb/lib.py').read())
import subprocess
if not os.path.exists('/content/globs.log'):
    subprocess.Popen('nohup python /content/wb/globs.py > /content/globs.log 2>&1 &',shell=True)
    subprocess.Popen('nohup python /content/wb/dnz.py > /content/dnz.log 2>&1 &',shell=True)
    time.sleep(40)
P(subprocess.run('nproc; free -g | head -2; tail -c 9000 /content/globs.log; echo; tail -70 /content/dnz.log',shell=True,capture_output=True,text=True).stdout)

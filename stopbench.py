# stop my own benchmark loop, parent first; touches nothing else
import subprocess,os,signal,time
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
def info(p): return sh(f'ps -o ppid=,args= -p {p}').strip()
for _ in range(3):
    ps=[p for p in sh("pgrep -f 'python /content/wb/[b]ench.py'").split()]
    if not ps: break
    for p in ps:
        i=info(p); pp=i.split()[0] if i else ''
        par=info(pp) if pp else ''
        print('bench',p,'started by',pp,par[:160])
        if pp and pp not in ('0','1') and ('kernel' not in par) and ('jupyter' not in par):
            gp=par.split()[0]; print('   its parent',gp,info(gp)[:160] if gp not in('0','1') else '')
            try: os.kill(int(pp),signal.SIGKILL)
            except Exception as e: print(e)
        for q in [p]+sh(f'pgrep -P {p}').split():
            try: os.kill(int(q),signal.SIGKILL)
            except Exception as e: print(e)
    time.sleep(3)

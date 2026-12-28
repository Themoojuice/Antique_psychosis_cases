import subprocess,time,os
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
if not os.path.exists('/content/st2.log'):
    sh('cp /content/wb/stage/ships_log_scraper.py /content/ships/; rm -f /content/ships/harvest/nznews.json')
    subprocess.Popen('cd /content/ships && (python ships_log_scraper.py --only nznews) > /content/st2.log 2>&1 &',shell=True); time.sleep(15)
print(sh('tail -n 6 /content/st1.log; echo ==; tail -n 5 /content/st2.log; ls -la /content/ships/found'))

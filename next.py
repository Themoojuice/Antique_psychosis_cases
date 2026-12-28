import subprocess,time,os
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
if not os.path.exists('/content/ships'): sh('git clone -q --depth 1 https://github.com/Themoojuice/Antique_psychosis_cases /content/ships')
sh('cp /content/wb/stage/ships_log_scraper.py /content/ships/')
if not os.path.exists('/content/st1.log'):
    subprocess.Popen('cd /content/ships && (python ships_log_scraper.py --only hospital; python ships_log_scraper.py --only nznews; python ships_log_scraper.py --only volunteers) > /content/st1.log 2>&1 &',shell=True); time.sleep(20)
print(sh('tail -n 12 /content/st1.log; ls -la /content/ships/found'))

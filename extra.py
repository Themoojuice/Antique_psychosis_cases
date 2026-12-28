sh("pkill -f 'wb/[d]rafts_run.py'")
if not os.path.exists('/content/draft_run2.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run2.py > /content/draft_run2.log 2>&1 &',shell=True); time.sleep(12)
P(sh('tail -n 4 /content/draft_run2.log; echo --; grep -h Error /content/draft.log | tail -2 | cut -c1-500; tail -n 3 /content/draft.log | cut -c1-300'))

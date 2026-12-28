if not os.path.exists('/content/draft_run4.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run4.py > /content/draft_run4.log 2>&1 &',shell=True); time.sleep(12)
P(sh('tail -n 4 /content/draft_run4.log; echo --; grep -h -E "Error|OOM|Available KV|LOADED|items|DRAFTDONE" /content/draft.log | tail -8 | cut -c1-300; tail -n 2 /content/draft.log | cut -c1-300'))

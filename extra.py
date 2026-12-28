sh("pkill -f 'wb/[d]rafts_run.py'")
if not os.path.exists('/content/draft_run2.log'): subprocess.Popen('nohup python3 /content/wb/drafts_run2.py > /content/draft_run2.log 2>&1 &',shell=True); time.sleep(12)
P(sh('tail -n 4 /content/draft_run2.log; echo --; grep -h Error /content/draft.log | tail -2 | cut -c1-500; tail -n 3 /content/draft.log | cut -c1-300'))
H=json.load(open('/content/h/hw.json'))
tr=re.compile(r"irons|flogg|mutin|overboard|\bfight|drunk|refus\w+ duty|sick\w*|\bill\b|died|death|punish|strange|quarrel|knife|attack",re.I)
md=re.compile(r"insan\w*|lunat\w*|derang\w*|craz\w+|madness|\bmad\b|mental\w*|deliri\w*|hallucin\w*|maniac|raving|melanch\w*|\bfits?\b(?! out| up)|epilep\w*|suicid\w*|straight jacket|nervous\w*",re.I)
L=[[h['id'],re.sub(r'\s+',' ',re.sub(r'[\[\]]','',h['title'])).strip()[:170],h['col'],h['pages'],h['y0'],sorted({m.lower() for m in tr.findall(h['d'])})[:10],sorted({m.lower() for m in md.findall(h['d'])})[:6],h['note']] for h in H]
ship('hwlist',L); ship('blind',json.load(open('/content/h/blind.json')))

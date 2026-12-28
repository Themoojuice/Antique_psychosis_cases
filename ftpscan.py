exec(open('/content/wb/lib.py').read())
import pathlib
D=pathlib.Path('/content/ftp'); idx=json.load(open(D/'index.json'))
MAD=re.compile(r"\b(?:insan\w*|lunat\w*|lunac\w*|mad(?:ness|man)?\b(?!\s*(?:-|e\b))|craz[ey]\w*|derang\w*|out of (?:his|her|their) (?:mind|head|senses)|(?:lost|deprived of|bereft of) (?:his |her )?(?:reason|senses)|melanchol\w*|deliri\w*|epilep\w*|convuls\w*|fits\b|a fit\b|strai(?:t|ght)[ -]?(?:jacket|waistcoat)|asylum|raving|dement\w*|hallucinat\w*|unsound mind|idiot\w*|imbecil\w*|mental\w*|monoman\w*|mania\w*|hypoc\w*|d\.\s?t\.?s?\b|horrors)\b",re.I)
SHIP=re.compile(r"\b(?:ship|ship's|barque|bark|brig|schooner|steamer|vessel|voyage|passage|on board|aboard|captain|capt|crew|sailor|sailors|seaman|seamen|mate|steward|cook|passengers?|immigrants?|emigrants?|overboard|cabin|forecastle|deck|surgeon|cutter|boatswain|irons)\b",re.I)
LOGC={'ships-logs-collection','logbooks-and-journals','whaling-logs','young-australia-shipboard-diary','fanny-trundle-diary','william-hamilton-diary','a-diary-and-journal-from-the-second-grinnell-expedition','antarctic-journals','journal-of-hezekiah-starbuck-1770-1775','diary-kept-on-board-the-ship-general-hancock-1778-july-september','post-boy-log-book','parma-diary','passat-diary','oriana-diary'}
out=[]; C=collections.Counter(); chars=collections.Counter()
for i,(c,lab,u) in idx.items():
    p=D/(i+'.txt')
    if not p.exists(): continue
    t=p.read_text(errors='replace'); chars[c]+=len(t); last=-10**9
    for m in MAD.finditer(t):
        w=t[max(0,m.start()-300):m.end()+320]; log=c in LOGC
        if m.start()-last<350: continue
        if not log and len({z.lower() for z in SHIP.findall(w)})<2: C[c+' (no ship)']+=1; continue
        last=m.start(); C[c]+=1; out.append((c,i,lab,m.group(0),re.sub(r'\s+',' ',w),m.start(),len(t)))
print('chars',sum(chars.values()),dict(chars)); print(C.most_common(60)); print('MISSING',sum(1 for i in idx if not (D/(i+'.txt')).exists()))
json.dump(out,open('/content/h/ftp_hits.json','w'),ensure_ascii=False)

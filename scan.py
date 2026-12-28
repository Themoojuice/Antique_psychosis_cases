# looks through the machine-read pages for possible madness and prints each passage once
import re,glob,json,pathlib,os
LEX=re.compile(r"craz[yeis]|\bcra[sz][yie]|insan|insain|in[sc]ane|derang|lunat|lunit|mad ?man|\b(gone|went|going|raving|turned|run|quite|stark|got|is|was|been) mad\b|\bmad(ness)?\b(?! (a|the|fast|up|out|all|sail|port|every|one|land|some|no|in|two|three))|raving|deliri|dilir|deler|(right|sound) mind|(out|off) (of )?his (mind|head|sen[cs]es?|reason)|lost his (mind|head|reason|sen[cs]es)|be?wi[t]?ch|\bwitch\b|horrors|tremens|\bin irons|str[ae]i?gh?t[ -]?ja[ck]|melanchol|\bfit(s|z)\b|\ba fit\b|asylum|overboard|over board|jump(ed|t)? over|confin|suicid|hallucin|halucin|\bwild\b|manic|mania|flighty|idiot|imbecil|silly|foolish|strange (action|conduct|notion|idea)|hang him|cut his throat|\bvisions?\b|ghost|spirits? (of|appear)|devil|haunt|voices|\bl[uo]+ne?y\b|\blousy\b",re.I)
SEEN=pathlib.Path('/content/scan_seen.json')
def scan(vols=None,again=False,w=130,lex=LEX,cap=400):
    seen=set(json.loads(SEEN.read_text())) if SEEN.exists() and not again else set()
    out=[]; new=0
    NAVY=re.compile(r'^(mhm_|\d\dfinal|\d\d-final|File22|LogBookOfTheUss)')
    for f in sorted(glob.glob('/content/read/*/*.txt')):
        v,n=f[14:-4].split('/'); k=v+'/'+n
        if vols and v not in vols: continue
        if k in seen: continue
        x=re.sub(r'\s+',' ',open(f).read()); new+=1; last=-999
        for m in lex.finditer(x):
            if m.start()-last<w: continue
            if re.match(r'over ?board|over board',m[0],re.I) and re.search(r'(threw|thrown|throw|hove|fell|washed|knocked|got|lost|heave|hoist\w*|put|case|hold|clear\w*)\W+(\w+\W+){0,3}$',x[max(0,m.start()-40):m.start()],re.I): continue
            if NAVY.match(v) and re.match(r'confin|in irons|over ?board|over board',m[0],re.I): continue
            last=m.start(); out.append(f'{v[:14]} {int(n)}: '+x[max(0,m.start()-w):m.end()+w])
        seen.add(k)
    if not vols: SEEN.write_text(json.dumps(sorted(seen)))
    print(f'scanned {new} new pages, {len(out)} passages'); print('\n'.join(out[:cap]))
def pages(v,a,b):
    for n in range(a,b):
        p=pathlib.Path(f'/content/read/{v}/{n:04d}.txt')
        if p.exists(): print(f'## {v} {n}\n'+p.read_text().strip())

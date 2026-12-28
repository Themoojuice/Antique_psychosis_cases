# typed-up logbooks of USS Essex, plus every other sea item whose own text can be searched already
ALL=json.load(open('/content/h/ia_logs.json'))
T=[k for k,x in ALL.items() if 'ranscription' in str(x.get('title')) and 'ssex' in str(x.get('title'))]
def text(k):
    r,s=G(f'https://archive.org/metadata/{k}/files',timeout=60)
    try: F=[f['name'] for f in r.json()['result']]
    except Exception as e: return k,None,str(e)[:80]
    t=[f for f in F if f.endswith('_djvu.txt')] or [f for f in F if f.endswith('.txt')]
    if not t: return k,None,str(F)[:200]
    r,s=G(f'https://archive.org/download/{k}/'+requests.utils.quote(t[0]),timeout=120)
    return k,(r.text if not isinstance(r,Exception) else None),t[0]
exec(open('/content/wb/scan.py').read())
os.makedirs('/content/essex_txt',exist_ok=True)
with ThreadPoolExecutor(5) as ex:
    for k,t,n in ex.map(text,T):
        if not t: P('no text',k,n); continue
        open(f'/content/essex_txt/{k}.txt','w').write(t); x=re.sub(r'\s+',' ',t); P('==',k,len(x)); last=-999
        for m in LEX.finditer(x):
            if m.start()-last<150: continue
            if re.fullmatch(r'over ?board|in irons|confin|spirits? (of|appear)|jump(ed|t)? over',m[0],re.I): continue
            last=m.start(); P('  ',x[max(0,m.start()-150):m.end()+170])

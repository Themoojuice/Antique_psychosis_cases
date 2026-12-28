import glob,re,subprocess,sys
try: from pypdf import PdfReader
except ImportError:
    subprocess.run([sys.executable,'-m','pip','install','-q','pypdf']); from pypdf import PdfReader
fs=glob.glob('/content/prod/harvest/**/*cammell*',recursive=True); print(fs)
for f in fs:
    if not f.lower().endswith('.pdf'): 
        t=open(f,encoding='utf-8',errors='replace').read()
    else: t='\n'.join(f'[p{i+1}] '+(p.extract_text() or '') for i,p in enumerate(PdfReader(f).pages))
    t=re.sub(r'\s+',' ',t); print(len(t))
    for m in re.finditer(r'del[ei]ri|raving|wander(ing|ed) in|light.?headed|out of his (mind|head)|insan|mad\b',t,re.I): print('*',t[max(0,m.start()-900):m.end()+700],'\n')

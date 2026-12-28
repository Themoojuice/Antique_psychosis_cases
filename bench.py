# usage: python bench.py MODEL KEY
def main():
    import sys,json,re,time,base64,io,pathlib
    from PIL import Image
    M,K=sys.argv[1],sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else 1400
    from vllm import LLM,SamplingParams
    D=pathlib.Path('/content/bench'); P=json.load(open(D/'pages.json'))
    def img(p):
        im=Image.open(D/p).convert('RGB'); 
        if im.width>W: im=im.resize((W,int(im.height*W/im.width)),Image.LANCZOS)
        b=io.BytesIO(); im.save(b,'JPEG',quality=88); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
    PR='This is a page of old handwriting, probably from a ship\'s logbook, journal or letter of the 1700s or 1800s. Transcribe every word exactly as written, line by line, keeping the original spelling. Output only the transcription.'
    kw={}; sysm=None; prompt=PR; ctk=None
    if K=='chandra':
        from chandra.prompts import PROMPT_MAPPING; prompt=PROMPT_MAPPING.get('ocr') or list(PROMPT_MAPPING.values())[0]
    if K=='lighton': prompt=''
    if K=='churro': sysm='Transcribe the entiretly of this historical documents to XML format.'; prompt=''
    if K.startswith('qwen'): ctk={'enable_thinking':False}
    llm=LLM(model=M,max_model_len=12000,gpu_memory_utilization=0.88,limit_mm_per_prompt={'image':1},trust_remote_code=True,max_num_seqs=16)
    ms=[]
    for p in P:
        c=[{'type':'image_url','image_url':{'url':img(p['img'])}}]
        if prompt: c.append({'type':'text','text':prompt})
        m=[]
        if sysm: m.append({'role':'system','content':sysm})
        m.append({'role':'user','content':c}); ms.append(m)
    sp=SamplingParams(temperature=0.0,max_tokens=3000,repetition_penalty=1.03)
    t=time.time(); o=llm.chat(ms,sp,**({'chat_template_kwargs':ctk} if ctk else {})); dt=time.time()-t
    from rapidfuzz.distance import Levenshtein as L
    def cl(s):
        s=re.sub(r'\[[^\]a-z]{2,60}\]',' ',s); s=re.sub(r'<[^>]+>',' ',s); s=re.sub(r'[*_#|`]',' ',s).lower().replace('&','and'); s=re.sub(r"[^a-z0-9 ]",' ',s.replace('\n',' ')); return re.sub(r'\s+',' ',s).strip()
    R=[]; ne=nc=we=wc=hit=tot=0; ntok=0
    import collections
    for p,x in zip(P,o):
        h=x.outputs[0].text; ntok+=len(x.outputs[0].token_ids); a,b=cl(p['text']),cl(h); e=L.distance(a,b); ew=L.distance(a.split(),b.split())
        A=collections.Counter(w for w in a.split() if len(w)>=4); B=collections.Counter(w for w in b.split()); hi=sum(min(n,B[w]) for w,n in A.items()); 
        R.append(dict(img=p['img'],col=p['col'],work=p['work'],cer=round(e/max(1,len(a)),3),wer=round(ew/max(1,len(a.split())),3),rec=round(hi/max(1,sum(A.values())),3),hyp=h)); ne+=min(e,len(a)); nc+=len(a); we+=min(ew,len(a.split())); wc+=len(a.split()); hit+=hi; tot+=sum(A.values())
    json.dump(R,open(D/f'res_{K}_{W}.json','w'),ensure_ascii=False)
    g=collections.defaultdict(list)
    for r in R: g[r['col']].append(r)
    print(f'RESULT {K} w{W} pages {len(P)} CER {ne/nc:.3f} WER {we/wc:.3f} longword recall {hit/tot:.3f} | {dt:.0f}s {len(P)/dt:.2f} pages/s tokens {ntok}',{c:(round(sorted(x["cer"] for x in v)[len(v)//2],3),round(sum(x["rec"] for x in v)/len(v),3)) for c,v in g.items()},flush=True)

if __name__=='__main__': main()

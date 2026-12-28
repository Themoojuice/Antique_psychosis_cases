# keeps a handwriting model loaded and reads whatever pages are asked for in /content/jobs/*.json ([[volume, leaf], ...])
import sys,json,re,time,base64,io,pathlib,threading,queue,glob,os,requests
from concurrent.futures import ThreadPoolExecutor
W=int(os.environ.get('RW','1100')); MODEL=os.environ.get('RM','lightonai/LightOnOCR-3-4B')
R=pathlib.Path('/content/read'); R.mkdir(exist_ok=True); pathlib.Path('/content/jobs').mkdir(exist_ok=True)
S=requests.Session(); S.headers['User-Agent']='Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'
S.mount('https://',requests.adapters.HTTPAdapter(pool_connections=16,pool_maxsize=16))
def fetch(v,n):
    p=R/v/f'{n:04d}.jpg'
    if p.exists() and p.stat().st_size>3000: return p.read_bytes()
    p.parent.mkdir(exist_ok=True)
    for k in range(4):
        try:
            r=S.get(f'https://archive.org/download/{v}/page/n{n}_w1400.jpg',timeout=90)
            if r.status_code==200 and len(r.content)>3000: p.write_bytes(r.content); return r.content
            if r.status_code==404: return None
        except Exception: pass
        time.sleep(2+3*k)
    return None
def prep(v,n):
    from PIL import Image
    b=fetch(v,n)
    if not b: return None
    im=Image.open(io.BytesIO(b)).convert('RGB')
    if im.width>W: im=im.resize((W,int(im.height*W/im.width)),Image.LANCZOS)
    if im.height>1800: im=im.resize((int(im.width*1800/im.height),1800),Image.LANCZOS)
    o=io.BytesIO(); im.save(o,'JPEG',quality=88); return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
def main():
    from vllm import LLM,SamplingParams
    llm=LLM(model=MODEL,max_model_len=8192,gpu_memory_utilization=0.88,limit_mm_per_prompt={'image':1},trust_remote_code=True,max_num_seqs=16)
    sp=SamplingParams(temperature=0.0,max_tokens=1400,repetition_penalty=1.05)
    ex=ThreadPoolExecutor(12); n0=0; t0=time.time(); print('READY',flush=True)
    while True:
        todo=[]
        for f in sorted(glob.glob('/content/jobs/*.json')):
            for v,n in json.load(open(f)):
                if not (R/v/f'{n:04d}.txt').exists(): todo.append((v,n))
        if not todo: time.sleep(5); continue
        todo=todo[:72]; t=time.time(); im=list(ex.map(lambda a:prep(*a),todo)); td=time.time()-t
        ok=[(a,i) for a,i in zip(todo,im) if i]
        for a,i in zip(todo,im):
            if not i: (R/a[0]/f'{a[1]:04d}.txt').write_text('')
        if ok:
            o=llm.chat([[{'role':'user','content':[{'type':'image_url','image_url':{'url':i}}]}] for a,i in ok],sp,use_tqdm=False)
            for (a,i),x in zip(ok,o): (R/a[0]/f'{a[1]:04d}.txt').write_text(x.outputs[0].text)
        n0+=len(ok); print(time.strftime('%H:%M:%S'),'read',len(ok),'total',n0,f'download {td:.0f}s all {time.time()-t:.0f}s',f'{n0/(time.time()-t0):.2f} pages/s',todo[-1],flush=True)
if __name__=='__main__': main()

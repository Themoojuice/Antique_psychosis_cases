# keeps a handwriting model loaded and reads whatever pages are asked for in /content/jobs/*.json ([[volume, leaf], ...]); images are fetched ahead of time
import sys,json,re,time,base64,io,pathlib,threading,glob,os,requests,queue
from concurrent.futures import ThreadPoolExecutor
W=int(os.environ.get('RW','1100')); MODEL=os.environ.get('RM','lightonai/LightOnOCR-3-4B'); BATCH=240
R=pathlib.Path('/content/read'); R.mkdir(exist_ok=True); pathlib.Path('/content/jobs').mkdir(exist_ok=True)
S=requests.Session(); S.headers['User-Agent']='Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'
S.mount('https://',requests.adapters.HTTPAdapter(pool_connections=16,pool_maxsize=16))
def fetch(v,n):
    p=R/v/f'{n:04d}.jpg'
    if p.exists() and p.stat().st_size>3000: return p.read_bytes()
    p.parent.mkdir(exist_ok=True)
    for k in range(4):
        try:
            r=S.get(f'https://archive.org/download/{v}/page/n{n}_w1100.jpg',timeout=90)
            if r.status_code==200 and len(r.content)>3000: return r.content
            if r.status_code in (404,403): return None
        except Exception: pass
        time.sleep(2+3*k)
    return None
def prep(a):
    from PIL import Image
    v,n=a
    try:
        b=fetch(v,n)
        if not b: return a,None
        im=Image.open(io.BytesIO(b)).convert('RGB')
        g=im.convert('L').resize((60,90)); px=list(g.getdata()); mean=sum(px)/len(px); sd=(sum((x-mean)**2 for x in px)/len(px))**.5
        w=W if im.width<=im.height*1.05 else int(W*1.5)
        if im.width>w: im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
        if im.height>1800: im=im.resize((int(im.width*1800/im.height),1800),Image.LANCZOS)
        o=io.BytesIO(); im.save(o,'JPEG',quality=88); return a,'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
    except Exception: return a,None
Q=queue.Queue(maxsize=560); busy=set()
def feeder():
    ex=ThreadPoolExecutor(14)
    while True:
        todo=[]
        for f in sorted(glob.glob('/content/jobs/*.json')):
            try: J=json.load(open(f))
            except Exception: continue
            for v,n in J:
                if (v,n) not in busy and not (R/v/f'{n:04d}.txt').exists(): todo.append((v,n))
                if len(todo)>=320: break
            if len(todo)>=320: break
        if not todo: time.sleep(4); continue
        busy.update(todo)
        for r in ex.map(prep,todo): Q.put(r)
def main():
    threading.Thread(target=feeder,daemon=True).start()
    from vllm import LLM,SamplingParams
    llm=LLM(model=MODEL,max_model_len=6144,gpu_memory_utilization=0.90,limit_mm_per_prompt={'image':1},trust_remote_code=True,max_num_seqs=40)
    sp=SamplingParams(temperature=0.0,max_tokens=1300,repetition_penalty=1.05)
    n0=0; t0=time.time(); print('READY',flush=True)
    while True:
        got=[Q.get()]; t=time.time()
        while len(got)<BATCH:
            try: got.append(Q.get(timeout=1.5 if len(got)<32 else 0.05))
            except queue.Empty: break
        for a,i in got:
            if not i: (R/a[0]).mkdir(exist_ok=True); (R/a[0]/f'{a[1]:04d}.txt').write_text('')
        ok=[x for x in got if x[1]]
        if ok:
            try:
                o=llm.chat([[{'role':'user','content':[{'type':'image_url','image_url':{'url':i}}]}] for a,i in ok],sp,use_tqdm=False)
                for (a,i),x in zip(ok,o): (R/a[0]/f'{a[1]:04d}.txt').write_text(x.outputs[0].text)
            except Exception as e: print('batch failed',type(e).__name__,str(e)[:200],flush=True)
        n0+=len(ok); print(time.strftime('%H:%M:%S'),'read',len(ok),'total',n0,f'{time.time()-t:.0f}s',f'{n0/(time.time()-t0):.2f} pages/s','waiting',Q.qsize(),got[-1][0],flush=True)
if __name__=='__main__': main()

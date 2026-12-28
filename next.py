exec(open('/content/wb/lib.py').read())
import subprocess
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
print(sh('tail -n 3 /content/st1.log'))
seen={}
for q in ('gemma-4-12B-it','gemma-4-12B FP8','gemma-4-12B w4a16','gemma-4-12B AWQ','gemma-4-26B-A4B w4a16','gemma-4-26B-A4B AWQ','gemma-4-26B-A4B-it-qat','gemma-4-12B-it-qat'):
    r,t=G('https://huggingface.co/api/models',params={'search':q,'sort':'downloads','direction':-1,'limit':12})
    if isinstance(r,Exception): P(q,r); continue
    for m in r.json():
        if 'GGUF' in m['id'].upper() or 'mlx' in m['id'].lower() or m['id'] in seen: continue
        seen[m['id']]=m.get('downloads')
def size(i):
    r,t=G(f'https://huggingface.co/api/models/{i}/tree/main',timeout=40)
    try: return round(sum(f.get('size',0) for f in r.json() if f['path'].endswith('.safetensors'))/1e9,1)
    except Exception: return None
for i in list(seen)[:45]: P(i,seen[i],size(i),'GB')

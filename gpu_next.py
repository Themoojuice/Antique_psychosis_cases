exec(open('/content/wb/lib.py').read())
def models(q):
    r,t=G('https://huggingface.co/api/models?'+q)
    try: return [(m['id'],m.get('downloads'),m.get('createdAt','')[:10]) for m in r.json()]
    except Exception as e: return tx(r)
print('VLM',models('pipeline_tag=image-text-to-text&sort=downloads&direction=-1&limit=70'))
for a in ('Qwen','google','allenai','stanford-oval','datalab-to','nanonets','lightonai','PaddlePaddle','zai-org','numind','Kansallisarkisto','Riksarkivet','mistralai','OpenGVLab'):
    print(a,models(f'author={a}&sort=createdAt&direction=-1&limit=25'))
for m in ('datalab-to/chandra-ocr-2','stanford-oval/churro-3B'):
    r,t=G(f'https://huggingface.co/{m}/raw/main/config.json'); print('CFG',m,re.sub(r'\s+',' ',r.text)[:900])
    r,t=G(f'https://huggingface.co/api/models/{m}'); 
    try: j=r.json(); print(m,j.get('safetensors',{}).get('total'),[s['rfilename'] for s in j['siblings']][:30])
    except Exception as e: print(tx(r))
r,t=G('https://huggingface.co/stanford-oval/churro-3B/raw/main/README.md'); print(r.text[:4000])
print('.'*60000)

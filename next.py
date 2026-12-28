exec(open('/content/wb/lib.py').read())
seen=set()
for q in ('Qwen3.5','Qwen3.6','Qwen3 AWQ','Qwen3.5 AWQ','Qwen3.5 GPTQ','Qwen3.5 FP8','gemma-4','gemma 3 qat w4a16','Mistral Small AWQ','Ministral 3','gpt-oss-20b','EuroLLM','Qwen3 30B A3B'):
    r,t=G('https://huggingface.co/api/models',params={'search':q,'sort':'downloads','direction':-1,'limit':14,'full':'false'})
    if isinstance(r,Exception): P(q,r); continue
    P('##',q)
    for m in r.json():
        if m['id'] in seen: continue
        seen.add(m['id']); P('  ',m['id'],m.get('downloads'),'gated' if m.get('gated') else '',(m.get('pipeline_tag') or ''),str(m.get('createdAt'))[:10])

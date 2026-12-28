exec(open('/content/wb/bench_pages.py').read())
r,t=G('https://huggingface.co/stanford-oval/churro-3B/raw/main/README.md'); i=r.text.find('Usage'); print(r.text[4000:9000])
import subprocess
print(subprocess.run('''/content/v/bin/python -c "
from chandra.prompts import PROMPT_MAPPING as P
for k,v in P.items(): print(k,'>>>',v[:1500])
"''',shell=True,capture_output=True,text=True).stdout[:5000])
r,t=G('https://huggingface.co/lightonai/LightOnOCR-3-4B/raw/main/README.md'); i=r.text.find('vLLM'); print(r.text[i-200:i+3500])

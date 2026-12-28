exec(open('/content/wb/lib.py').read())
import subprocess
print(subprocess.run('nvidia-smi; free -g; df -h /content; python --version; pip list 2>/dev/null | grep -i -E "^(torch|transformers|vllm|accelerate|pillow|opencv|flash)"',shell=True,capture_output=True,text=True).stdout)
r,t=G('https://huggingface.co/api/models?author=hstolte&sort=downloads&direction=-1&limit=60')
try: print([(m['id'],m.get('downloads'),m.get('createdAt','')[:10]) for m in r.json()])
except Exception as e: print(tx(r))
for m in ('datalab-to/chandra-ocr-2','baidu/Unlimited-OCR-2','openbmb/MiniCPM-OCR-1.0','hstolte/Qwen3.8-Flash-Next-HTR','hstolte/ERNIE-5.5-Flash-Preview-HTR','hstolte/LFM3-1.7B-HTR-SO4','stanford-oval/churro-3B','datalab-to/surya-ocr-2.5','llamaindex/OCRia-1'):
    r,t=G(f'https://huggingface.co/{m}/raw/main/README.md'); print('=====',m,'\n',(r.text if not isinstance(r,Exception) else str(r))[:5000])
print('.'*60000)

exec(open('/content/wb/lib.py').read())
import subprocess
open('/content/setup.sh','w').write('''
pip install -q uv hf_transfer > /content/pip.log 2>&1
uv venv -q --python 3.12 /content/v >> /content/pip.log 2>&1
uv pip install -q --python /content/v/bin/python vllm chandra-ocr pillow requests rapidfuzz qwen-vl-utils huggingface_hub hf_transfer >> /content/pip.log 2>&1
echo INSTALLED >> /content/pip.log
/content/v/bin/python -c "import vllm,transformers,torch;print('vllm',vllm.__version__,'tf',transformers.__version__,'torch',torch.__version__)" >> /content/pip.log 2>&1
export HF_HUB_ENABLE_HF_TRANSFER=1
for m in datalab-to/chandra-ocr-2 stanford-oval/churro-3B lightonai/LightOnOCR-3-4B Qwen/Qwen3.5-9B Qwen/Qwen3.5-4B; do /content/v/bin/hf download $m --quiet >> /content/dl.log 2>&1; echo "GOT $m" >> /content/dl.log; done
''')
if not os.path.exists('/content/pip.log'):
    subprocess.Popen('nohup bash /content/setup.sh > /content/setup.out 2>&1 &',shell=True); time.sleep(100)
print(subprocess.run('tail -5 /content/pip.log; tail -5 /content/dl.log; du -sh /root/.cache/huggingface 2>/dev/null; df -h /content | tail -1',shell=True,capture_output=True,text=True).stdout)
for m in ('lightonai/LightOnOCR-3-4B','datalab-to/indra-ocr','datalab-to/surya-ocr-2.5','b-straub/LightOnOCR-3-1B-Historic-German-Handwriting'):
    r,t=G(f'https://huggingface.co/{m}/raw/main/README.md'); print('=====',m,'\n',(r.text if not isinstance(r,Exception) else str(r))[:4500])
print('.'*60000)

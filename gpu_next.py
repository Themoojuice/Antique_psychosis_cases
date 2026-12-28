exec(open("/content/wb/jobs2.py").read())
exec(open("/content/wb/jobs4.py").read())
exec(open("/content/wb/jobs3.py").read())
import subprocess,time,os,json,glob,pathlib
os.makedirs('/content/h',exist_ok=True)
exec(open("/content/wb/lib.py").read())
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
VER='3'; vf=pathlib.Path('/content/reader_ver')
if (vf.read_text() if vf.exists() else '')!=VER:
    sh("pkill -f 'python /content/wb/[r]eader.py'; sleep 3; pkill -9 -f '[V]LLM::EngineCore'; sleep 3"); vf.write_text(VER)
if not os.path.exists('/content/hold') and not sh("pgrep -f 'python /content/wb/[r]eader.py'").strip(): subprocess.Popen('nohup /content/v/bin/python /content/wb/reader.py > /content/reader.log 2>&1 &',shell=True); time.sleep(1); print('started reader')
print(sh('date; grep -h -E "Error|failed|concurrency|KV cache" /content/reader.log | tail -4 | cut -c1-300; tail -n 2 /content/reader.log | cut -c1-250; nvidia-smi | grep "MiB /"; ls /content/read | wc -l; find /content/read -name "*.txt" | wc -l')[-3000:])
exec(open("/content/wb/scan.py").read())
scan()
try: exec(open('/content/wb/extra.py').read())
except Exception:
    import traceback; print(traceback.format_exc()[-700:])

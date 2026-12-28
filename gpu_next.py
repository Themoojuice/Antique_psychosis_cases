import os
print(__import__('subprocess').run('date',shell=True,capture_output=True,text=True).stdout.strip())
if os.path.exists('/content/wb/gpu_do.py'): exec(open('/content/wb/gpu_do.py').read())

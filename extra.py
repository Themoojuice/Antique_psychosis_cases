if not os.path.exists('/content/voc.log'): subprocess.Popen('nohup nice -n 15 python3 /content/wb/voc.py > /content/voc.log 2>&1 &',shell=True); time.sleep(2)
P(sh('tail -n 6 /content/voc.log; nproc; free -g | head -2; df -h /content | tail -1; ls /content/glob | wc -l'))

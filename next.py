exec(open('/content/wb/ftpscan.py').read())
import subprocess
print(collections.Counter(o[3].lower() for o in out).most_common(60))
ship('ftplogs',[o for o in out if o[0] in LOGC]); ship('ftpletters',[o for o in out if o[0] not in LOGC])
P(subprocess.run('grep -v HEAD /content/globs.log | tail -c 7000; tail -1 /content/ftp.log',shell=True,capture_output=True,text=True).stdout); P('CHKEND')

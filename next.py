exec(open('/content/wb/lib.py').read())
import pathlib, csv, subprocess
csv.field_size_limit(10**9); H=pathlib.Path('/content/h')
if not os.path.exists('/content/glob.log'): subprocess.Popen('nohup python /content/wb/glob_dl.py > /content/glob.log 2>&1 &',shell=True)
z=zipfile.ZipFile(H/'HMS_NHS.zip'); P(z.read('HMS_NHS_data/README.txt').decode()[:6800])
for n in ('HMS_NHS','HMS_NHS_2'):
    z=zipfile.ZipFile(H/(n+'.zip')); c=collections.Counter(); ex={}; subj=set()
    with z.open('HMS_NHS_data/classifications.csv') as fh:
        for row in csv.DictReader(io.TextIOWrapper(fh,'utf-8',errors='replace')):
            w=row['workflow_name']; c[w]+=1
            if w not in ex or (c[w]==40): ex[w]=(row['subject_ids'],row['subj.filename'],row['annotations'][:700])
            subj.add(row['subject_ids'])
    P('=====',n,'subjects',len(subj)); 
    for w,k in c.most_common(): P(w,k,ex[w])
P(subprocess.run('tail -2 /content/glob.log',shell=True,capture_output=True,text=True).stdout)
P('PROBE5END')

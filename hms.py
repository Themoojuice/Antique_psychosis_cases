exec(open('/content/wb/lib.py').read())
import csv,pathlib,datetime
csv.field_size_limit(10**9); H=pathlib.Path('/content/h')
COL={'1. ':'adm','2. ':'entry','3. ':'name','4. ':'quality','5. ':'age','7. ':'born','8. ':'ship','9. ':'port','10.':'from','11.':'complaint','12.':'discharge','13.':'disposed','14.':'days',"'QU":'quality',"'YE":'yrs',"'HO":'disposed'}
def vals(a):
    o={}; k=0
    def walk(t):
        nonlocal k
        for x in t:
            v=x.get('value')
            if isinstance(v,list) and v and isinstance(v[0],dict) and ('task_label' in v[0] or 'task' in v[0]): walk(v); continue
            if isinstance(v,list) and v and isinstance(v[0],dict): v=v[0].get('label') or v[0].get('value')
            if isinstance(v,dict): v=v.get('label') if v.get('label') is not None else v.get('value')
            lab=str(x.get('task_label') or ''); 
            if isinstance(x.get('value'),dict) and not re.search(r'#\s*\d+',lab): lab=str(x['value'].get('select_label') or '')
            m=re.findall(r'#\s*(\d+)',lab); k=int(m[-1]) if m else k+1
            if v not in (None,''): o[k]=str(v).strip()
    walk(a); return o
def run():
    rows={}   # (page)->{row->{col:[answers]}}
    meta={}
    for n in ('HMS_NHS','HMS_NHS_2'):
        z=zipfile.ZipFile(H/(n+'.zip'))
        with z.open('HMS_NHS_data/classifications.csv') as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh,'utf-8',errors='replace')):
                c=COL.get(r['workflow_name'][:3])
                if not c: continue
                f=re.sub(r'\s+1?\.jpg$|\.jpg$','',r['subj.filename']).strip(); meta.setdefault(f,(r['subject_ids'],r['location.zooniverse.project'],r['location.zooniverse.plain']))
                try: o=vals(json.loads(r['annotations']))
                except Exception as e: continue
                p=rows.setdefault(f,{})
                for i,v in o.items(): p.setdefault(i,{}).setdefault(c,[]).append(v)
    return rows,meta
def best(v):
    c=collections.Counter(re.sub(r'\s+',' ',x).strip().lower() for x in v); top=c.most_common(1)[0][0]
    for x in v:
        if re.sub(r'\s+',' ',x).strip().lower()==top: return re.sub(r'\s+',' ',x).strip(),c[top],len(v)
def yr(s):
    m=re.search(r'(1[89]\d\d)',s or ''); return int(m[1]) if m else None

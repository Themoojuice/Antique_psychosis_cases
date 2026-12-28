#!/usr/bin/env python3
"""
READ SCANNED LOGBOOKS
=====================
About 4,400 handwritten logbooks and sea journals have been photographed page by page and put on the Internet Archive. Hardly any have been
typed up. This reads them with an open handwriting model and flags the pages where somebody may have lost his mind.

data/logbooks.csv lists every volume. Each run takes the next ones that have not been read and marks them off.

In Google Colab (Runtime > Change runtime type > L4 GPU):
    !python read_handwriting.py --minutes 60          # about 3,000 pages, or 15 volumes
    !python read_handwriting.py --volume KWM-762      # one volume, by its Internet Archive name

What it finds goes to found/flagged_logbooks.csv. The full text of every page it reads goes to harvest/logbooks, one file per volume.
The model gets roughly one long word in five wrong. Use its text to find a page, then read the page itself: every line has a link.
"""
import argparse, base64, csv, gzip, io, json, os, queue, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent; LIST = HERE / 'data' / 'logbooks.csv'; TEXTS = HERE / 'harvest' / 'logbooks'; FOUND = HERE / 'found'
MODEL = 'lightonai/LightOnOCR-3-4B'; ENV = Path('/content/reading_tools') if Path('/content').exists() else HERE / 'reading_tools'
AGENT = 'Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'

# Words that lead to a disturbed sailor, with the misreadings that the model tends to make
WORDS = re.compile(r"craz[yeis]|\bcra[sz][yie]|insan|insain|in[sc]ane|derang|lunat|lunit|\bl[uo]+ne?y\b|\blousy\b|mad ?man|\b(gone|went|going|raving|turned|run|quite|stark|got|is|was|been) mad\b|\bmadness\b|raving|deliri|dilir|deler|(right|sound) mind|(out|off) (of )?his (mind|head|sen[cs]es?|reason)|"
                   r"lost his (mind|head|reason|sen[cs]es)|be?wi[t]?ch|\bwitch\b|horrors|tremens|\bin irons|str[ae]i?gh?t[ -]?ja[ck]|melanchol|\bfit(s|z)\b|\ba fit\b|asylum|over ?board|jump(ed|t)? over|suicid|hallucin|halucin|\bwild\b|\bmania|flighty|idiot|imbecil|silly|"
                   r"strange (action|conduct|notion|idea)|\bvisions?\b|ghost|\bhaunt|\bvoices\b", re.I)
WEAK = re.compile(r'over ?board|jump|in irons|\bwild|silly|lousy|visions?|ghost|a fit|fits|witch|voices', re.I)                     # on their own these usually mean something else
NOT_A_MAN = re.compile(r"(threw|thrown|throw|hove|heave|washed|knocked|got|lost|hoist\w*|put|case|clear\w*|blubber|oil|casks?|anchor|dog|pig|hog)\W+(\w+\W+){0,3}$", re.I)
PEOPLE = re.compile(r"\b(he|him|his|man|men|captain|capt|mate|cook|steward|boy|seaman|sailor|boatsteerer|boat ?steerer|cooper|carpenter|blacksmith|hand|kanaka|portuguese|passenger|she|her|one of)\b", re.I)

def already_read():
    """Every passage that has been dealt with: read and coded, read and set aside, drafted by machine, or turned down by it."""
    done = set(); c = HERE / 'coding'
    if (c / 'read_already.txt').exists(): done |= set((c / 'read_already.txt').read_text(encoding='utf-8').split('\n'))
    for p in (c / 'added_by_machine.tsv', c / 'machine_said_no.tsv'):
        if p.exists():
            with p.open(encoding='utf-8', newline='') as f: done |= {k for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE) for k in r['key'].split(' + ')}
    return done

FIND_COLS = ['collection', 'key', 'ref', 'date', 'where', 'name', 'age', 'group', 'diagnosis', 'text', 'url', 'lat', 'lon']
def gather(quiet=False):
    """Puts every flagged passage that nobody has dealt with into found/new_finds.csv, whichever script flagged it."""
    csv.field_size_limit(10 ** 9); finds = {}
    for p in sorted(FOUND.glob('flagged_*.csv')):
        with p.open(encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f): finds[r['key']] = r
    done = already_read(); new = [r for k, r in finds.items() if k not in done]; FOUND.mkdir(exist_ok=True)
    with (FOUND / 'new_finds.csv').open('w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, FIND_COLS, extrasaction='ignore', restval=''); w.writeheader(); w.writerows(new)
    if not quiet: print(f'{len(finds)} passages flagged altogether, {len(finds) - len(new)} of them dealt with before, {len(new)} new.' + (' Next: draft_rows.py' if new else ''), flush=True)
    return new

def tools():
    """Installs the reading model's software once, in its own folder, and carries on from inside it."""
    if os.environ.get('READING_TOOLS') == 'yes': return
    card = subprocess.run('nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits', shell=True, capture_output=True, text=True)
    if card.returncode: sys.exit('Skipped: this step needs a graphics card. In Colab: Runtime > Change runtime type > L4 GPU, then Run all again.')
    if int(card.stdout.split()[0]) < 20000:                          # a T4, for example, has 15 GB
        sys.exit('Skipped: Colab had no L4 free and gave you an older graphics card that is too small for this step. Nothing is lost. Try again later, or pick another card under Runtime > Change runtime type (an A100 should do, but costs more units).')
    py = ENV / 'bin' / 'python'
    if not (ENV / 'ready').exists():
        print('Installing the handwriting reader. This takes three or four minutes, once per session ...', flush=True)
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'uv'], check=True)
        subprocess.run([sys.executable, '-m', 'uv', 'venv', '-q', '--python', '3.12', str(ENV)], check=True)
        subprocess.run([sys.executable, '-m', 'uv', 'pip', 'install', '-q', '--python', str(py), 'vllm>=0.30', 'pillow', 'requests', 'huggingface_hub'], check=True); (ENV / 'ready').write_text('')
    os.environ['READING_TOOLS'] = 'yes'; os.environ.setdefault('VLLM_LOGGING_LEVEL', 'ERROR'); os.environ.setdefault('HF_HUB_DISABLE_PROGRESS_BARS', '1')
    subprocess.run(['pkill', '-9', '-f', 'VLLM::Engine'])                              # left over if an earlier step was stopped by hand: it would still hold the graphics card
    log = HERE / 'reading_log.txt'
    with log.open('w', encoding='utf-8') as f: code = subprocess.run([str(py), *sys.argv], stderr=f).returncode      # the software's own chatter goes to the log
    if code: print('It stopped with an error. The end of reading_log.txt says:\n' + '\n'.join(log.read_text(encoding='utf-8', errors='replace').splitlines()[-12:]), flush=True)
    sys.exit(code)

def finish():
    """Ends the reading model's helper processes as well, so that the next step finds the graphics card empty."""
    sys.stdout.flush(); subprocess.run(['pkill', '-9', '-P', str(os.getpid())]); os._exit(0)

def volumes():
    with LIST.open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f))
def save_list(rows):
    with LIST.open('w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)

def flag(volume, title, year, pages):
    """pages: {leaf number: text}. Returns one row per flagged page, with the end of the page before and the start of the page after."""
    out = []
    for n in sorted(pages):
        t = re.sub(r'\s+', ' ', pages[n]); hits = []
        for m in WORDS.finditer(t):
            before, near = t[max(0, m.start() - 45):m.start()], t[max(0, m.start() - 110):m.end() + 110]
            if re.search(r'overboard|over board', m[0], re.I) and NOT_A_MAN.search(before): continue
            if WEAK.fullmatch(m[0]) and not PEOPLE.search(near): continue
            hits.append(m)
        if not hits: continue
        strong = [m for m in hits if not WEAK.fullmatch(m[0])]; first = (strong or hits)[0]; a, b = max(0, min(m.start() for m in hits) - 500), max(m.end() for m in hits) + 700
        text = (re.sub(r'\s+', ' ', pages.get(n - 1, ''))[-350:] + ' // ' if a == 0 and pages.get(n - 1) else '') + t[a:b][:3200] + (' // ' + re.sub(r'\s+', ' ', pages.get(n + 1, ''))[:500] if b >= len(t) and pages.get(n + 1) else '')
        out.append({'collection': 'logbooks', 'key': f'log {volume} n{n}', 'ref': title, 'date': year, 'where': f'image {n}', 'name': '', 'age': '', 'group': "scanned logbook", 'diagnosis': '; '.join(dict.fromkeys(m[0].lower() for m in (strong + hits)[:4])), 'text': text,
                    'url': f'https://archive.org/details/{volume}/page/n{n}/mode/1up', 'lat': '', 'lon': '', 'strong': len(strong)})
    return out

def main():
    a = argparse.ArgumentParser(description='Read scanned logbooks for madness.'); a.add_argument('--minutes', type=float, default=60); a.add_argument('--volume', action='append'); a.add_argument('--volumes', type=int, default=0, help='stop after this many'); a = a.parse_args()
    tools(); end = time.time() + a.minutes * 60
    import requests
    from PIL import Image
    http = requests.Session(); http.headers['User-Agent'] = AGENT; http.mount('https://', requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16))
    def get(url, tries=4, **k):
        for i in range(tries):
            try:
                r = http.get(url, timeout=90, **k)
                if r.status_code == 200: return r
                if r.status_code in (403, 404): return None
            except requests.RequestException: pass
            time.sleep(2 + 3 * i)
        return None
    def page_count(v):
        r = get(f'https://iiif.archive.org/iiif/{v}/manifest.json')
        if r:
            d = r.json(); n = len(d.get('items') or (d.get('sequences') or [{}])[0].get('canvases') or [])
            if n: return n
        r = get(f'https://archive.org/metadata/{v}/metadata'); return int((r.json().get('result') or {}).get('imagecount') or 0) if r else 0
    def picture(job):
        v, n = job
        try:
            r = get(f'https://archive.org/download/{v}/page/n{n}_w1100.jpg')
            if not r or len(r.content) < 3000: return job, None
            im = Image.open(io.BytesIO(r.content)).convert('RGB'); w = 1100 if im.width <= im.height * 1.05 else 1650
            if im.width > w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
            if im.height > 1800: im = im.resize((int(im.width * 1800 / im.height), 1800), Image.LANCZOS)
            b = io.BytesIO(); im.save(b, 'JPEG', quality=88); return job, 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
        except Exception: return job, None
    rows = volumes(); by = {r['id']: r for r in rows}
    todo = [by.get(v) or {'id': v, 'title': v, 'year': '', 'pages': '', 'read_on': ''} for v in a.volume] if a.volume else [r for r in rows if not r['read_on']]
    if a.volumes: todo = todo[:a.volumes]
    if not todo: print('Every logbook on the list has been read.'); return
    print(f"{sum(1 for r in rows if r['read_on'])} of {len(rows)} logbooks read so far. Loading the handwriting reader ...", flush=True)
    part = TEXTS / 'half_read.json'; TEXTS.mkdir(parents=True, exist_ok=True)
    half = {v: {int(k): t for k, t in p.items()} for v, p in json.loads(part.read_text(encoding='utf-8')).items()} if part.exists() else {}      # a volume that was cut off last time
    todo.sort(key=lambda r: r['id'] not in half); ready = queue.Queue(maxsize=520); left = {}; stop = threading.Event()
    def feed():                                                   # fetches pictures ahead of time so that the graphics card never waits
        with ThreadPoolExecutor(12) as ex:
            for r in todo:
                if stop.is_set(): break
                n = int(r['pages'] or 0) or page_count(r['id'])
                if not n: ready.put((r['id'], None, None)); continue
                r['pages'] = n; wanted = [k for k in range(2, n) if k not in half.get(r['id'], {})] or [n - 1]; left[r['id']] = len(wanted)
                for (v, k), im in ex.map(picture, [(r['id'], k) for k in wanted]):
                    ready.put((v, k, im))
                    if stop.is_set(): return
        ready.put(None)
    threading.Thread(target=feed, daemon=True).start()
    from vllm import LLM, SamplingParams
    model = LLM(model=MODEL, max_model_len=6144, gpu_memory_utilization=0.90, limit_mm_per_prompt={'image': 1}, max_num_seqs=40)
    how = SamplingParams(temperature=0, max_tokens=1300, repetition_penalty=1.05); texts = half; done = 0; flagged = 0; t0 = time.time(); finished = 0; over = False
    print('Reading.', flush=True); FOUND.mkdir(exist_ok=True); path = FOUND / 'flagged_logbooks.csv'; old = []
    if path.exists():
        with path.open(encoding='utf-8', newline='') as f: old = list(csv.DictReader(f))
    while not over:
        batch = []
        while len(batch) < 200:
            try: x = ready.get(timeout=2 if len(batch) > 40 else 60)
            except queue.Empty: break
            if x is None: over = True; break
            batch.append(x)
        images = [x for x in batch if x[2]]
        if images:
            for (v, k, _), o in zip(images, model.chat([[{'role': 'user', 'content': [{'type': 'image_url', 'image_url': {'url': im}}]}] for _, _, im in images], how, use_tqdm=False)): texts.setdefault(v, {})[k] = o.outputs[0].text
            done += len(images)
        for v, k, im in batch:
            if k is None: by.get(v, {}).update(read_on='could not be opened'); continue
            texts.setdefault(v, {}).setdefault(k, ''); left[v] -= 1
            if left[v]: continue
            r = next(r for r in todo if r['id'] == v); new = flag(v, r['title'], r['year'], texts[v]); keys = {x['key'] for x in new}; old = [x for x in old if x['key'] not in keys] + new
            with gzip.open(TEXTS / f'{v}.json.gz', 'wt', encoding='utf-8') as f: json.dump({'title': r['title'], 'model': MODEL, 'pages': texts.pop(v)}, f, ensure_ascii=False)
            r.update(read_on=date.today().isoformat(), flagged=len(new)); flagged += len(new); finished += 1
            print(f"   {r['title'][:90]}: {r['pages']} pages, {len(new)} to look at", flush=True)
            with path.open('w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, ['collection', 'key', 'ref', 'date', 'where', 'name', 'age', 'group', 'diagnosis', 'text', 'url', 'lat', 'lon', 'strong'], restval=''); w.writeheader(); w.writerows(old)
            save_list(rows)
        if time.time() > end: stop.set(); break
        if images: print(f'      {done} pages so far, {done / (time.time() - t0) * 60:.0f} a minute', flush=True)
    part.write_text(json.dumps({v: p for v, p in texts.items() if p}, ensure_ascii=False), encoding='utf-8')
    gather()
    print(f'Done for now: {finished} logbooks finished, {done} pages, {flagged} pages to look at.' + (' The volume it was in the middle of carries on next time.' if not over else ''), flush=True); finish()

if __name__ == '__main__': main()

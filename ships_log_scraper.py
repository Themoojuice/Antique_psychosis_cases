#!/usr/bin/env python3
"""
SHIPS' LOG PSYCHOSIS SCRAPER
============================
Searches six open collections of ships' records for madness, fits, melancholy and delirium, and lists what it finds.

    catalogue   UK National Archives: every naval surgeon's journal, plus Admiralty letters and marine records
    typed       Female Convicts Research Centre: typed transcripts of surgeons' journals on convict ships
    navy        naval-history.net: Royal Navy logs, 1914-22
    whaling     whalinghistory.org: 35 whaling logbooks and the Dennis Wood shipping ledgers
    books       about 900 out-of-copyright voyage books from Project Gutenberg and the Internet Archive (data/books.csv)
    voyages     State Library of Queensland: every convict on every transport from England (for the denominators)

In Google Colab:
    !python ships_log_scraper.py                    # everything. Allow about two hours
    !python ships_log_scraper.py --minutes 20       # stop after 20 minutes
    !python ships_log_scraper.py --only whaling     # just one collection

You can stop it and start it again: it remembers what it has already downloaded (folder "harvest").
Results go in the folder "found". The one to open first is found/new_finds.csv: passages that nobody has read yet.

The typed transcripts belong to the Female Convicts Research Centre and are for educational or non-commercial use.
Keep their text in your own session: do not upload it to a public place.
"""
import argparse, csv, io, json, os, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from html import unescape
from pathlib import Path

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'requests', 'beautifulsoup4', 'lxml'], check=True)
    import requests
    from bs4 import BeautifulSoup

HARVEST, FOUND = Path('harvest'), Path('found')
HERE = Path(__file__).resolve().parent
SEARCH_AGAIN = False                             # set by --search-again
HEADERS = {'User-Agent': 'Mozilla/5.0 (research; ships log psychosis project; github.com/Themoojuice/Antique_psychosis_cases)'}
DEADLINE = None                                  # set by --minutes

def out_of_time(): return DEADLINE is not None and time.time() > DEADLINE

_local = threading.local()
def get(url, tries=4, **kw):
    """Fetch a page politely: one connection per worker, short pause, back off when the server is unhappy."""
    s = getattr(_local, 's', None)
    if s is None:
        s = _local.s = requests.Session(); s.headers.update(HEADERS)
    err = None
    for k in range(tries):
        try:
            r = s.get(url, timeout=60, **kw)
            if r.status_code == 200: time.sleep(0.25); return r
            err = f'HTTP {r.status_code}'
            if r.status_code in (403, 404): break
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(3 * (k + 1))
    raise RuntimeError(f'{err} for {url}')

# ----------------------------------------------------------------------------------------------------------------------
# What counts as a find. Strongest group first: the first one that matches in the diagnosis wins.
# ----------------------------------------------------------------------------------------------------------------------
LEXICON = [                                      # misspellings are the transcribers' own: each one hid a real case
    ('feigned or doubted', r'feign|malinger|simulat|sham(?:med|ming)|pretend'),
    ('puerperal', r'puerper\w*\s+(?:mania|insan)|mania\s+puerper'),
    ('alcohol', r'd[ei]l[aeiou]r\w*\s*(?:et|e)?\s*(?:tremens|tremefaciens|ebrio)|mania\s+a\s+potu|dipsomani|ebriosit|alcoholi|intoxicat|drunk|inebri|temulentia'),
    ('psychosis or mania', r'\b(?:mono|theo|eroto|nympho|megalo|klepto|pyro|demono)?mania\b|maniac|insan|lunac|lunatic|monomani|mental(?:ly)?\s+(?:derang|alienat|aberrat|diseas|disorder|disturb|affect|unsound|infirm|debilit|incapac|excite|afflict|condition|state|distress)|alienatio|aberration|unsound\s+(?:of\s+)?mind|'
                           r'derang\w*\s+(?:of\s+)?(?:the\s+|his\s+|her\s+)?(?:mind|intellect|reason|mental)|deranged|hallu[cs]\w*nat|delusion|\bmad(?:ness|man)?\b|frenzy|paranoi|vesania|raving|incoheren|bewilder|'
                           r'(?:affect\w*|disorder\w*|diseas\w*|aberrat\w*|alienat\w*)\s+(?:of|in)\s+(?:the\s+|his\s+|her\s+)?(?:mind|intellect|reason|brain)|(?:diseased|disordered|disturbed|distracted|wandering|deranged)[\'\u2019"]?\s+(?:mind|intellect|reason|brain)|'
                           r'out\s+of\s+(?:his|her)\s+(?:mind|senses|head)|(?:loss|lost|depriv\w*)\s+(?:of\s+)?(?:his\s+|her\s+)?(?:reason|senses|intellect)'),
    ('melancholia', r'm[ea]l[ae]nchol|h[yi]p\w{1,3}chondriasis|hydrochondriasis|hypochondriosis|hypochondriac\b(?!\s+region)|despond|deject|depress\w*\s+(?:of\s+)?(?:spirits|mind)|mental\s+depress|low\s+spirit|nervous\s+depress'),
    ('nostalgia', r'n[ao]st[ae]lg|home\s*sick'),
    ('intellectual disability or dementia', r'amentia|dementia|idio[tc]|[ei]mb[ei]c[ei]l|fatuit|fatuous|weak\s+(?:in\s+)?(?:mind|intellect)|general\s+paralysis|paralysis\s+of\s+the\s+insane'),
    ('hysteria or functional', r'h[yi]ster(?!itis|ic\s+passion)|catalep|ecstasi|trance|somnambul|globus'),
    ('epilepsy or seizures', r'[ae]p[ei]l[eiy][ps]|elilip|convuls|\bfits?\b|eclampsia'),
    ('delirium', r'phren[ei]t|phrens[iy]|d[ei]l[aeiou]ri|delil[iu]r|encephalitis|brain\s+fever'),
    ('heat', r'coup\s+de\s+soleil|sun\s*stroke|insolat|heat\s*(?:stroke|apoplex)|ictus\s+solis|calenture'),
    ('other neurological', r'chorea|paralys|hemipleg|parapleg|apoplex|cephal|vertigo|tetan|neuralg|tremor'),
]
LEX = [(g, re.compile(p, re.I)) for g, p in LEXICON]
PSY_ANY = re.compile('|'.join(p for g, p in LEXICON if g != 'other neurological'), re.I)
# for free-running logs, where "fit" and "mad" usually mean something else
LOG_WORDS = re.compile(r"\b(?:insan\w*|lunat\w*|lunac\w*|mad(?:ness|man)?\b(?!\s*-)|craz[ey]\w*|derang\w*|out of (?:his|her) (?:mind|head|senses)|mental\w*|melanchol\w*|deliri\w*|epilep\w*|convuls\w*|fits\b|a fit\b|"
                       r"strai(?:t|ght)[ -]?(?:jacket|waistcoat)|asylum|raving|hypo\b|dement\w*|hallucinat\w*)", re.I)

# ----------------------------------------------------------------------------------------------------------------------
# Reading the National Archives' summaries, e.g.
#   Folios 5-6: case no 9, Henry Ifield, aged 31; sick or hurt, mania, attacked with ...; put on sick list 19 November
#   1841, discharged 20 February 1842 at Hobart Town.
# The reading notes in coding/ point at entries by number, so split_entries must not change.
# ----------------------------------------------------------------------------------------------------------------------
MONTHS = {m: i for i, m in enumerate(
    'january february march april may june july august september october november december'.split(), 1)}
MON = '|'.join(MONTHS)
DATE = rf'(\d{{1,2}})(?:st|nd|rd|th)?\s+({MON})\s*,?\s*(\d{{4}})?'
FOLIO = re.compile(r'(?=\bFolios?\s*\d+[a-zA-Z]?(?:\s*(?:-|–|to|and|&)\s*\d+[a-zA-Z]?)?\s*[:.,])')
NAME = re.compile(r"""^(?:Folios?[^:.,]*[:.,]\s*)?
    (?:case\s*(?:no\.?|number|nos\.?)?\s*:?\s*(?P<case>\d+[a-z]?)\s*[,;:.]?\s*)?
    (?P<name>(?:\[?(?:Mr|Mrs|Miss|Dr|Lieut\w*|Captain|Capt|Sergeant|Corporal|Private|Revd?|Lt|Wm|Jno|Jas|Thos|Chas)\.?\]?\s+)?[A-Z\[][\w'’.\-\[\]\?\(\) ]{1,60}?)\s*
    [,;]\s*""", re.X)

def iso(d, m, y):
    try: return date(int(y), MONTHS[m.lower()], int(d)).isoformat()
    except Exception: return ''

def dates(text):
    return [(m.start(), m.group(1), m.group(2), m.group(3)) for m in re.finditer(DATE, text, re.I)]

def fix_years(ds, default=None):
    """a date with no year borrows it from the next (or last) dated one"""
    ys = [d[3] for d in ds]
    for i in range(len(ys)):
        if not ys[i]:
            ys[i] = next((y for y in ys[i + 1:] if y), None) or next((y for y in reversed(ys[:i]) if y), None) or default
    return [iso(d[1], d[2], y) if y else '' for d, y in zip(ds, ys)]

def split_entries(paras):
    for p in paras:
        for e in FOLIO.split(p):
            e = e.strip()
            if e: yield e

def parse_entry(e):
    r = dict(folio='', case_no='', name='', age='', role='', dx='', on_date='', off_date='', off_text='', group='', in_dx=False)
    m = re.match(r'Folios?\s*([\d\w]+(?:\s*(?:-|–|to|and|&)\s*[\d\w]+)?)', e)
    if m: r['folio'] = re.sub(r'\s+', '', m.group(1)).replace('–', '-')
    m = NAME.match(e)
    if m and re.search(r'\bage[ds]?\b|\[age|disease|sick or hurt|put on|taken ill', e[:260], re.I):
        r['name'] = re.sub(r'\s+', ' ', m.group('name')).strip(' ,;'); r['case_no'] = m.group('case') or ''
    m = re.search(r'\bcase\s*(?:no\.?|number)\s*(\d+[a-z]?)', e, re.I)
    if m and not r['case_no']: r['case_no'] = m.group(1)
    m = re.search(r'\bage[ds]?\s*(?:about|abt|around)?\s*:?\s*\[?(\d{1,2})(?:\s*(?:½|1/2|and a half))?\s*(months|weeks|days|years)?', e, re.I)
    if m:
        a = float(m.group(1)); u = (m.group(2) or 'years').lower()
        r['age'] = round(a / 12, 2) if u == 'months' else round(a / 52, 2) if u == 'weeks' else round(a / 365, 2) if u == 'days' else int(a)
    m = re.search(r'\bage[ds]?\b[^,;]*[,;]\s*(.{0,120}?)[;,.]?\s*(?:case\s*n|disease|sick or hurt|disorder|complain)', e, re.I)
    if m: r['role'] = m.group(1).strip(' ,;.')
    m = re.search(r'(?:disease or hurt|disease or wound|diseases? or hurts?|sick or hurt|disease|hurt or disease)\s*[,:;]?\s*(.+)$', e, re.I | re.S)
    if m:
        tail = m.group(1)
        cut = re.search(r'\.\s|;\s*(?:put on|taken|admitted|discharged)|,\s*(?:put on|taken ill|admitted|discharged|complain|attacked|seized|has |was |had |he |she |on )', tail)
        r['dx'] = (tail[:cut.start()] if cut else tail[:160]).strip(' ,;.')[:200]
    ds = dates(e); pos = {d[0]: y for d, y in zip(ds, fix_years(ds))}
    def at(mm):
        for d in ds:
            if d[0] >= mm.start(): return pos[d[0]]
        return ''
    m = re.search(rf'(?:put on (?:the )?(?:sick )?list|taken ill|admitted|put on)\W{{0,4}}(?:at sea\W+|on\s+)?{DATE}', e, re.I)
    if m: r['on_date'] = at(m)
    m = re.search(r'(?:discharged|died|put off (?:the )?(?:sick )?list|invalided|sent)\b.{0,60}?' + DATE, e, re.I | re.S)
    if m: r['off_date'] = at(m)
    m = re.search(r'\b(died|discharged[^.;]{0,90}|invalided[^.;]{0,60}|sent [^.;]{0,90}|put off[^.;]{0,60})', e, re.I)
    if m: r['off_text'] = re.sub(r'\s+', ' ', m.group(1))[:110]
    for g, p in LEX:
        if p.search(r['dx']): r['group'], r['in_dx'] = g, True; break
    if not r['group']:
        for g, p in LEX:
            if g != 'other neurological' and p.search(e): r['group'] = g; break
    return r

# ----------------------------------------------------------------------------------------------------------------------
# 1. UK National Archives
# ----------------------------------------------------------------------------------------------------------------------
TNA = 'https://beta.nationalarchives.gov.uk'
JOURNAL_TERMS = ['"disease or hurt"', '"sick or hurt"', '"numerical abstract"', '"nosological synopsis"', '"convict ship"',
                 'convicts surgeon', '"during which time"', '"surgeon superintendent"', '"medical journal"', '"emigrant ship"']
MADNESS_TERMS = ['insane', 'insanity', 'lunatic', 'lunacy', 'mania', 'maniac', 'maniacal', 'melancholia', 'melancholy', 'deranged',
                 'derangement', 'madness', 'madman', '"raving"', 'delirious', 'delirium', '"delirium tremens"', 'epilepsy', 'epileptic',
                 'convulsions', 'hysteria', 'hysterical', 'idiot', 'idiotic', 'imbecile', 'imbecility', 'amentia', 'dementia', 'nostalgia',
                 'homesickness', 'hypochondria', 'hypochondriasis', 'phrenitis', 'hallucinations', 'delusion', 'delusions', '"unsound mind"',
                 '"out of his mind"', '"weak intellect"', '"weak mind"', 'feigned', 'feigning', 'malingering', 'puerperal', 'catalepsy',
                 '"strait jacket"', '"strait waistcoat"', '"lunatic asylum"', '"mental derangement"', '"mental illness"', '"nervous debility"',
                 'Bedlam', 'Hoxton', '"low spirits"', 'despondency', 'desponding', 'fancied', 'Pentonville', '"solitary confinement"',
                 '"separate confinement"', '"silent system"', 'sunstroke', '"coup de soleil"', 'paralysis', 'chorea', 'intellect', 'electrified']

class Records:
    """Finished downloads, one JSON line each, so that nothing is fetched twice."""
    def __init__(self, path):
        self.path = path; path.parent.mkdir(parents=True, exist_ok=True); self.lock = threading.Lock(); self.d = {}
        if path.exists():
            for l in path.open(encoding='utf-8'):
                try: r = json.loads(l); self.d[r['id']] = r
                except ValueError: pass
        self.f = path.open('a', encoding='utf-8')
    def add(self, r):
        with self.lock: self.d[r['id']] = r; self.f.write(json.dumps(r, ensure_ascii=False) + '\n'); self.f.flush()

def tna_search(term, page):
    s = BeautifulSoup(get(f'{TNA}/catalogue/search/', params={'q': term, 'collection': 'ADM', 'page': page}).text, 'lxml')
    m = re.search(r'Showing results\s+[\d,]+[–-][\d,]+ of ([\d,]+)', s.get_text(' '))
    hits = []
    for li in s.select('li[id^="record-"]'):
        dd = [x.get_text(' ', strip=True) for x in li.select('dl.etna-result-attributes dd')]
        hits.append({'id': li['id'].replace('record-', ''), 'ref': dd[2] if len(dd) > 2 else '', 'date': dd[1] if len(dd) > 1 else ''})
    return (int(m.group(1).replace(',', '')) if m else 0), hits

def tna_record(hit):
    s = BeautifulSoup(get(f"{TNA}/catalogue/id/{hit['id']}/").text, 'lxml'); r = dict(hit, paras=[])
    for dt in s.find_all('dt'):
        dd = dt.find_next_sibling('dd'); k = dt.get_text(' ', strip=True)
        if dd is None: continue
        if k.startswith('Description'):
            r['paras'] = [re.sub(r'\s+', ' ', p.get_text(' ')).strip() for p in dd.find_all('p')] or [re.sub(r'\s+', ' ', dd.get_text(' ')).strip()]
        elif k.startswith('Reference'): r['ref'] = re.sub(r'\s+', ' ', dd.get_text(' ')).strip() or r['ref']
    return r

def harvest_catalogue(workers=5):
    index_path = HARVEST / 'catalogue_index.json'; HARVEST.mkdir(exist_ok=True)
    idx = json.loads(index_path.read_text()) if index_path.exists() else {'hits': {}, 'done': []}
    done = {tuple(x) for x in idx['done']}
    def walk(term, journals_only):
        page = 1
        while not out_of_time():
            if (term, page) not in done:
                total, hits = tna_search(term, page)
                if page == 1 and total > 9000: return            # too common a word to be any use
                for h in hits:
                    if h['ref'].startswith('ADM 101/') or not journals_only: idx['hits'].setdefault(h['id'], h)
                done.add((term, page))
                if not hits or page * 20 >= total: done.add((term, 'end'))
            if (term, 'end') in done: return
            page += 1
    known = HERE / 'data' / 'catalogue_records.csv'                # every record found in December 2026
    if known.exists():
        with known.open(encoding='utf-8', newline='') as f:
            for r in csv.DictReader(f): idx['hits'].setdefault(r['id'], r)
    errors = []
    if SEARCH_AGAIN or not known.exists():
        print('Catalogue: searching for records ...', flush=True)
        jobs = [(t, True) for t in JOURNAL_TERMS] + [(t, False) for t in MADNESS_TERMS]
        with ThreadPoolExecutor(workers) as ex: errors = [e for e in (_quiet(ex.submit(walk, *j)) for j in jobs) if e]
    idx['done'] = sorted(done, key=str); index_path.write_text(json.dumps(idx))
    for e in errors[:3]: print('   problem:', e)
    recs = Records(HARVEST / 'catalogue_records.jsonl')
    todo = [h for i, h in idx['hits'].items() if i not in recs.d]
    print(f"Catalogue: {len(idx['hits'])} records listed, {len(todo)} still to download", flush=True)
    t0 = time.time(); n = [0]
    def one(h):
        if out_of_time(): return
        recs.add(tna_record(h)); n[0] += 1
        if n[0] % 100 == 0:
            left = (len(todo) - n[0]) * (time.time() - t0) / n[0] / 60
            print(f'   {n[0]} of {len(todo)} downloaded, about {left:.0f} minutes left', flush=True)
    with ThreadPoolExecutor(workers) as ex: errors = [e for e in map(_quiet, [ex.submit(one, h) for h in todo]) if e]
    if errors: print(f'   {len(errors)} failed (they will be tried again next time), first: {errors[0]}')
    return list(recs.d.values())

def _quiet(future):
    try: future.result(); return None
    except Exception as e: return str(e)

def flag_catalogue(recs):
    out = []; entries = 0
    for rec in sorted(recs, key=lambda r: r['ref']):
        if rec['ref'].startswith('ADM 101/'):
            for k, e in enumerate(split_entries(rec['paras'])):
                entries += 1
                if not PSY_ANY.search(e): continue
                r = parse_entry(e)
                if r['group']: out.append(dict(collection='catalogue', key=f"{rec['ref']}#{k}", ref=rec['ref'], date=rec['date'], where='folio ' + r['folio'], name=r['name'],
                                               age=r['age'], group=r['group'], diagnosis=r['dx'], text=e, url=f"{TNA}/catalogue/id/{rec['id']}/"))
        else:
            t = ' '.join(rec['paras']); m = LOG_WORDS.search(t)
            if m: out.append(dict(collection='catalogue', key=rec['ref'], ref=rec['ref'], date=rec['date'], where='', name='', age='', group='letter or service record',
                                  diagnosis=m.group(0), text=t, url=f"{TNA}/catalogue/id/{rec['id']}/"))
    print(f'Catalogue: {entries} sick-list entries read, {len(out)} flagged')
    return out

# ----------------------------------------------------------------------------------------------------------------------
# 2. Typed convict-ship journals (PDF)
# ----------------------------------------------------------------------------------------------------------------------
def harvest_typed():
    try: from pypdf import PdfReader
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pypdf'], check=True); from pypdf import PdfReader
    folder = HARVEST / 'typed'; folder.mkdir(parents=True, exist_ok=True)
    base = 'https://femaleconvicts.org.au'
    try: page = get(base + '/convict-ships/convict-ship-records').text
    except RuntimeError as e:
        print(f'Typed journals: the site turned this computer away ({e}).\n   Nothing lost: all 127 transcripts were read for the case table in December 2026.'); return []
    s = BeautifulSoup(page, 'lxml')
    links = sorted({requests.compat.urljoin(base, a['href']) for a in s.find_all('a', href=True) if a['href'].lower().endswith('.pdf')})
    print(f'Typed journals: {len(links)} PDFs'); out = []
    for i, u in enumerate(links):
        if out_of_time(): break
        name = requests.utils.unquote(u.rsplit('/', 1)[1])[:-4]; cache = folder / (name + '.json')
        if not cache.exists():
            try: pages = [p.extract_text() or '' for p in PdfReader(io.BytesIO(get(u).content)).pages]
            except Exception as e: print('   skipped', name, '-', e); continue
            cache.write_text(json.dumps(pages))
        for n, text in enumerate(json.loads(cache.read_text()), 1):
            text = re.sub(r'\s+', ' ', text)
            for m in PSY_ANY.finditer(text):
                if re.fullmatch(r'fits?', m.group(0), re.I) and not re.search(r'epilep|convuls|hyster', text[max(0, m.start() - 200):m.end() + 200], re.I): continue
                out.append(dict(collection='typed', key=f'{name} p{n}', ref=name, date='', where=f'page {n}', name='', age='', group=next(g for g, p in LEX if p.search(m.group(0))),
                                diagnosis=m.group(0), text=text[max(0, m.start() - 250):m.end() + 350], url=u)); break
    print(f'Typed journals: {len(out)} pages flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 3. Royal Navy logs, 1914-22
# ----------------------------------------------------------------------------------------------------------------------
def harvest_navy(workers=4):
    folder = HARVEST / 'navy'; folder.mkdir(parents=True, exist_ok=True); base = 'https://www.naval-history.net/'
    index = get(base + 'OWShips-LogBooksWW1.htm').content.decode('windows-1252', 'replace')
    links = sorted({h.split('#')[0].lstrip('/') for h in re.findall(r'href="([^"]*OWShips-WW1-[^"]+?\.htm)', index)})
    print(f'Navy logs: {len(links)} ships')
    day = re.compile(rf'\b(\d{{1,2}})\s+({MON})\s+(19[12]\d)\b', re.I)
    def one(h):
        f = folder / h
        if not f.exists():
            if out_of_time(): return []
            f.write_bytes(get(base + h).content)
        t = f.read_bytes().decode('windows-1252', 'replace')
        t = unescape(re.sub(r'<(?:br|/p|/div)[^>]*>', '\n', t)); t = re.sub(r'<[^>]+>', ' ', t); t = re.sub(r'[ \t\r\f\v]+', ' ', t)
        t = re.sub(r'(\w)\n(?=[a-z])', r'\1 ', t); marks = [(m.start(), iso(*m.groups())) for m in day.finditer(re.sub(r'\n', ' ', t))]; out = []
        for m in LOG_WORDS.finditer(t):
            d = next((x[1] for x in reversed(marks) if x[0] <= m.start()), '')
            out.append(dict(collection='navy', key=f'{h[:-4]} {d}', ref=re.sub(r'^OWShips-WW1-\d+-|\.htm$', '', h).replace('_', ' '), date=d, where='', name='', age='',
                            group='ship\'s log', diagnosis=m.group(0), text=re.sub(r'\s+', ' ', t[max(0, m.start() - 200):m.end() + 200]), url=base + h))
        return out
    with ThreadPoolExecutor(workers) as ex: res = [f for f in ex.map(lambda h: _safe(one, h), links)]
    out = [x for r in res for x in r]; print(f'Navy logs: {len(out)} passages flagged'); return out

def _safe(fn, *a):
    try: return fn(*a)
    except Exception as e: print('   skipped', a[0].get('title', '') if isinstance(a[0], dict) else a[0], '-', e or type(e).__name__); return []

# ----------------------------------------------------------------------------------------------------------------------
# 4. Whaling
# ----------------------------------------------------------------------------------------------------------------------
def harvest_whaling():
    url = 'https://whalinghistory.org/pike/ThirtyFiveLogbooks_v7.html'; f = HARVEST / 'whaling.html'; HARVEST.mkdir(exist_ok=True)
    if not f.exists(): f.write_bytes(get(url).content)
    html = f.read_text(encoding='utf-8', errors='replace')
    def block(name): return json.loads(re.search(rf'<script[^>]*id="{name}"[^>]*>(.*?)</script>', html, re.S).group(1))
    E, T, W = block('data-entries'), block('data-etext')['t'], block('data-dwtext'); out = []; day0 = date(1840, 1, 1)
    for e, text in zip(E['entries'], T):
        text = text if isinstance(text, str) else ' '.join(map(str, text or [])); m = LOG_WORDS.search(text)
        if not m: continue
        v = E['voyages'][e[0]]; d = (day0 + timedelta(days=e[1])).isoformat()
        out.append(dict(collection='whaling', key=f"{v['ship']} {d}", ref=v['ship'], date=d, where=f'page {e[9]}', name='', age='', group="ship's log", diagnosis=m.group(0), text=text, url=url,
                        lat=e[2] / 100 if e[2] is not None else '', lon=e[3] / 100 if e[3] is not None else ''))
    for i, w in enumerate(W):
        t = w[0]; m = LOG_WORDS.search(t)                       # w[1] is the modern editor's note
        if m: out.append(dict(collection='whaling', key=f'Dennis Wood {i}', ref='Dennis Wood ledgers', date='', where=f'entry {i}', name='', age='', group='shipping ledger', diagnosis=m.group(0), text=t, url=url))
    print(f"Whaling: {len(E['entries'])} log days and {len(W)} ledger entries read, {len(out)} flagged"); return out

# ----------------------------------------------------------------------------------------------------------------------
# 5. Voyage books
# ----------------------------------------------------------------------------------------------------------------------
BOOK_WORDS = re.compile(r"\b(insane|insanity|derange(?:d|ment)|lunatics?|lunacy|mad(?:ness|man|men|house)|(?:went|gone|going|ran|run|became|stark|raving|half|quite)\s+mad|maniacs?|mania|deliri(?:um|ous)|melancholia|hallucinat\w*|"
                        r"delusions?|(?:out of|lost) (?:his|their|her) (?:mind|senses|reason|wits)|(?:bereft|deprived) of (?:reason|his senses|his reason)|crazy|crazed|raving|unhinged|unsound mind|aberration of mind|mental aberration|"
                        r"hypochondri\w*|epilep(?:sy|tic)|demented|imbecil\w*|mental (?:derange\w*|disease|disorder\w*|alienation))\b", re.I)
PERSON = re.compile(r"\b(he|she|him|man|men|captain|mate|sailor|seaman|crew|officer|cook|surgeon|doctor|passenger|convict|steward|boy|woman|soldier|marine|lieutenant|patient|cases?)\b", re.I)
def book_text(b):
    f = HARVEST / 'books' / f"{b['source']}_{b['id']}.txt"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        if b['source'] == 'gutenberg':
            i = b['id']; base = 'https://mirror.csclub.uwaterloo.ca/gutenberg/' + ('/'.join(i[:-1]) if len(i) > 1 else '0') + f'/{i}/'   # a mirror, as Gutenberg asks of scripts
            names = set(re.findall(r'href="([^"/?]+\.txt)"', get(base).text)); raw = get(base + next(n for n in (f'{i}-0.txt', f'{i}-8.txt', f'{i}.txt') if n in names)).content
        else: raw = get(f"https://archive.org/download/{b['id']}/{b['id']}_djvu.txt").content
        try: t = raw.decode('utf-8')
        except UnicodeDecodeError: t = raw.decode('cp1252', 'replace')
        f.write_text(re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t) if b['source'] == 'archive' else t), encoding='utf-8')
    return f.read_text(encoding='utf-8')
def harvest_books(workers=4):
    with (HERE / 'data' / 'books.csv').open(encoding='utf-8', newline='') as f: books = list(csv.DictReader(f))
    print(f'Books: {len(books)} to read', flush=True)
    done = []
    def one(b):
        if out_of_time(): return []
        done.append(1)
        if len(done) % 100 == 0: print(f'   {len(done)} books', flush=True)
        t = book_text(b); out = []; last = -10 ** 9; url = f"https://www.gutenberg.org/ebooks/{b['id']}" if b['source'] == 'gutenberg' else f"https://archive.org/details/{b['id']}"
        for m in BOOK_WORDS.finditer(t):
            c = t[max(0, m.start() - 170):m.end() + 230]
            if m.start() - last < 500 or not PERSON.search(c): continue
            last = m.start(); where = f'{100 * m.start() / len(t):.1f}%'
            sig = re.sub('[^a-z]', '', t[m.start():m.start() + 160].lower())[:36]     # named by its words, because the percentage shifts a little between editions
            out.append(dict(collection='books', key=f"book {b['id']} {sig}", ref=b['title'], date='', where=where + ' of the way through', name='', age='', group='voyage book', diagnosis=m.group(0), text=t[max(0, m.start() - 500):m.end() + 700], url=url))
        return out
    with ThreadPoolExecutor(workers) as ex: res = list(ex.map(lambda b: _safe(one, b), books))
    out = [x for r in res for x in r]; print(f'Books: {len(out)} passages flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 6. Convict numbers, for rates
# ----------------------------------------------------------------------------------------------------------------------
SLQ = ('https://www.data.qld.gov.au/dataset/458eb59f-e5f1-466f-925b-9dbcebb4f073/resource/dbcfa4a6-3ec7-4264-bcee-43b21a470d34/'
       'download/slqbritishconvictregisters201605.csv')
def harvest_voyages():
    f = HARVEST / 'convict_registers.csv'; HARVEST.mkdir(exist_ok=True)
    if not f.exists(): f.write_bytes(get(SLQ).content)
    n = {}
    with f.open(encoding='utf-8', errors='replace', newline='') as fh:
        rd = csv.reader(fh); head = [h.strip().lower() for h in next(rd)]
        col = {k: next((i for i, h in enumerate(head) if k in h), None) for k in ('vessel', 'date of departure', 'place of arrival')}
        for row in rd:
            k = tuple((row[i].strip() if i is not None and i < len(row) else '') for i in col.values()); n[k] = n.get(k, 0) + 1
    FOUND.mkdir(exist_ok=True)
    with (FOUND / 'convict_voyages.csv').open('w', newline='', encoding='utf-8') as fo:
        w = csv.writer(fo); w.writerow(['ship', 'departure', 'destination', 'convicts']); [w.writerow([*k, v]) for k, v in sorted(n.items(), key=lambda x: str(x))]
    print(f'Voyages: {sum(n.values())} convicts on {len(n)} listed voyages'); return []

# ----------------------------------------------------------------------------------------------------------------------
JOBS = {'whaling': harvest_whaling, 'voyages': harvest_voyages, 'typed': harvest_typed, 'navy': harvest_navy, 'books': harvest_books,
        'catalogue': lambda: flag_catalogue(harvest_catalogue())}
FIELDS = ['collection', 'key', 'ref', 'date', 'where', 'name', 'age', 'group', 'diagnosis', 'text', 'url', 'lat', 'lon']

def save(path, rows):
    FOUND.mkdir(exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, FIELDS, extrasaction='ignore', restval=''); w.writeheader(); w.writerows(rows)

def already_read():
    """Every passage that has been read and coded, whether or not it turned out to be a case."""
    p = HERE / 'coding' / 'read_already.txt'
    return set(p.read_text(encoding='utf-8').split('\n')) if p.exists() else set()

def main():
    global DEADLINE, SEARCH_AGAIN
    a = argparse.ArgumentParser(description="Search ships' records for madness.")
    a.add_argument('--only', choices=JOBS, help='run one collection'); a.add_argument('--minutes', type=float, help='stop after this long')
    a.add_argument('--search-again', action='store_true', help='also search the National Archives for records added since December 2026')
    a = a.parse_args(); DEADLINE = time.time() + a.minutes * 60 if a.minutes else None; SEARCH_AGAIN = a.search_again
    for name, job in JOBS.items():
        if a.only and a.only != name: continue
        if out_of_time(): print('Out of time before', name); break
        try: rows = job()
        except Exception as e: print(f'{name}: could not finish ({e})'); continue
        if rows: save(FOUND / f'flagged_{name}.csv', rows)
    finds = []                                                       # this run and any earlier one
    for p in sorted(FOUND.glob('flagged_*.csv')):
        with p.open(encoding='utf-8', newline='') as f: finds += list(csv.DictReader(f))
    read = already_read(); new = [r for r in finds if r['key'] not in read]; save(FOUND / 'new_finds.csv', new)
    print(f'\nDone. {len(finds)} passages flagged, {len(new)} of them not read yet. Open found/new_finds.csv')

if __name__ == '__main__': main()

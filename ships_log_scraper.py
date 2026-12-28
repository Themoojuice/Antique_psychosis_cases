#!/usr/bin/env python3
"""
SHIPS' LOG PSYCHOSIS SCRAPER
============================
Searches open collections of ships' records for madness, fits, melancholy and delirium, and lists whatever nobody has read yet.

Still growing, so searched every time (new material only):
    volunteers  FromThePage: logs, sea diaries and colonial letters that volunteers are typing up (16,500 volumes and letters so far)
    diaries     State Library of South Australia: emigrants' diaries, a whaling log and company letters, with typed transcripts
    catalogue   UK National Archives: naval surgeons' journals, Admiralty letters and marine records added since December 2026

Read from end to end in December 2026, so skipped unless you ask (--everything, or --only and its name):
    voc         Dutch East India Company, 1602-1799: 4.8 million scans of handwriting, read by machine by the GLOBALISE project (6.3 GB)
    west        Dutch West India Company, Suriname, Berbice and Guiana, 1621-1806: handwriting read by machine by the Dutch National Archives (0.9 GB)
    hospital    Dreadnought Seamen's Hospital, London: 200,000 admissions, 1826-1930, typed up by volunteers
    nznews      New Zealand newspapers, 1839-1922 (Papers Past)
    typed       Female Convicts Research Centre: typed transcripts of surgeons' journals on convict ships
    navy        naval-history.net: Royal Navy logs, 1914-22
    whaling     whalinghistory.org: 35 whaling logbooks and the Dennis Wood shipping ledgers
    books       about 900 out-of-copyright voyage books from Project Gutenberg and the Internet Archive (data/books.csv)
    trials      Old Bailey, London, 1674-1913: every trial, typed up in full. Sailors who went mad, sworn to by their shipmates (0.3 GB)
    voyages     State Library of Queensland: every convict on every transport from England (for the denominators)

Scanned handwriting that nobody has typed up is the other half of the work: see read_handwriting.py.

In Google Colab:
    !python ships_log_scraper.py                    # what is new. A few minutes
    !python ships_log_scraper.py --only whaling     # one collection, from the beginning
    !python ships_log_scraper.py --everything       # all of it again, as a check. Allow three hours

You can stop it and start it again: it remembers what it has already downloaded (folder "harvest").
Results go in the folder "found". The one to open first is found/new_finds.csv: passages that nobody has read yet.
Then draft_rows.py turns them into rows of the master table.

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

HERE = Path(__file__).resolve().parent; HARVEST, FOUND = HERE / 'harvest', HERE / 'found'
SEARCH_AGAIN = True                              # look for material added since the last time
EVERYTHING = False                               # set by --everything
HEADERS = {'User-Agent': 'Mozilla/5.0 (research; ships log psychosis project; github.com/Themoojuice/Antique_psychosis_cases)'}
SCRIPT = {'User-Agent': 'Antique-psychosis-cases research script (non-commercial history of psychiatry; github.com/Themoojuice/Antique_psychosis_cases)'}   # for services meant for programs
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
            r = s.get(url, **{'timeout': 60, **kw})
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
    seen = set()
    if known.exists() and not EVERYTHING:
        with known.open(encoding='utf-8', newline='') as f: seen = {r['id'] for r in csv.DictReader(f)}
    todo = [h for i, h in idx['hits'].items() if i not in recs.d and i not in seen]
    print(f"Catalogue: {len(idx['hits'])} records listed, {len(seen)} of them read before, {len(todo)} to download", flush=True)
    t0 = time.time(); n = [0]
    def one(h):
        if out_of_time(): return
        recs.add(tna_record(h)); n[0] += 1
        if n[0] % 100 == 0:
            left = (len(todo) - n[0]) * (time.time() - t0) / n[0] / 60
            print(f'   {n[0]} of {len(todo)} downloaded, about {left:.0f} minutes left', flush=True)
    with ThreadPoolExecutor(workers) as ex: errors = [e for e in map(_quiet, [ex.submit(one, h) for h in todo]) if e]
    if errors: print(f'   {len(errors)} failed (they will be tried again next time), first: {errors[0]}')
    if known.exists():                                               # remember what has been read, so that the next session starts where this one stopped
        with known.open(encoding='utf-8', newline='') as f: old = {r['id']: r for r in csv.DictReader(f)}
        if any(i not in old for i in recs.d):
            for i, r in recs.d.items(): old.setdefault(i, r)
            with known.open('w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, ['id', 'ref', 'date'], extrasaction='ignore', restval='', lineterminator='\n'); w.writeheader(); w.writerows(sorted(old.values(), key=lambda r: (r['ref'], r['id'])))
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
# 7. Dreadnought Seamen's Hospital, Greenwich: admission registers, 1826-1930, typed up by volunteers
# ----------------------------------------------------------------------------------------------------------------------
DSH = 'https://tanc-ahrc.github.io/EngagingCrowds/data/'
DSH_COLUMNS = {'1. ': 'admission', '2. ': 'date', '3. ': 'name', '4. ': 'rank', '5. ': 'age', '8. ': 'ship', '9. ': 'port', '10.': 'from', '11.': 'complaint', '12.': 'discharged', '13.': 'how disposed of', "'QU": 'rank', "'HO": 'how disposed of'}
SENT_ON = re.compile(r'lunat|insan|asylum|mental', re.I)
def _register_answers(steps):
    """one volunteer's answers for one column of one page: {row number: text}"""
    out, n = {}, 0
    def walk(items):
        nonlocal n
        for x in items:
            v = x.get('value')
            if isinstance(v, list) and v and isinstance(v[0], dict) and ('task_label' in v[0] or 'task' in v[0]): walk(v); continue
            if isinstance(v, list) and v and isinstance(v[0], dict): v = v[0].get('label') or v[0].get('value')
            label = str(x.get('task_label') or '')
            if isinstance(v, dict):
                if not re.search(r'#\s*\d+', label): label = str(v.get('select_label') or '')
                v = v.get('label') if v.get('label') is not None else v.get('value')
            m = re.findall(r'#\s*(\d+)', label); n = int(m[-1]) if m else n + 1
            if v not in (None, ''): out[n] = str(v).strip()
    walk(steps); return out
SHORTHAND = re.compile(r"\bd\.? ?t\.?'?s?\b|\bg\.? ?p\.? ?[it]\b|\bmental|softening|hypochond|nervous debility|neurasth|shell ?shock|psychos|psycho-|general par[ae]|homesick|incoher", re.I)      # how the ward clerks wrote it
def harvest_hospital():
    import zipfile
    csv.field_size_limit(10 ** 9); pages = {}; links = {}
    for name in ('HMS_NHS', 'HMS_NHS_2'):
        f = HARVEST / f'{name}.zip'; HARVEST.mkdir(exist_ok=True)
        if not f.exists(): f.write_bytes(get(DSH + name + '.zip', headers=SCRIPT).content)
        with zipfile.ZipFile(f) as z, z.open('HMS_NHS_data/classifications.csv') as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, 'utf-8', errors='replace')):
                col = DSH_COLUMNS.get(r['workflow_name'][:3])
                if not col: continue
                page = re.sub(r'\s+1?\.jpg$|\.jpg$', '', r['subj.filename']).strip(); links.setdefault(page, r['subject_ids'])
                try: answers = _register_answers(json.loads(r['annotations']))
                except ValueError: continue
                for i, v in answers.items(): pages.setdefault(page, {}).setdefault(i, {}).setdefault(col, []).append(v)
    out = []; n = 0
    def best(v):                                                # three volunteers typed each entry: take the commonest version
        c = {}
        for x in v: k = re.sub(r'\s+', ' ', x).strip(); c.setdefault(k.lower(), [0, k]); c[k.lower()][0] += 1
        return max(c.values(), key=lambda t: t[0])[1]
    for page, lines in pages.items():
        for i, cols in lines.items():
            n += 1; e = {k: best(v) for k, v in cols.items()}; what, how = e.get('complaint', ''), e.get('how disposed of', '')
            if not (PSY_ANY.search(what) or SHORTHAND.search(what) or SENT_ON.search(how)): continue
            y = re.search(r'1[89]\d\d', e.get('date', '') or page)
            out.append(dict(collection='hospital', key=f'dreadnought {page} {i}', ref=e.get('ship', ''), date=y.group() if y else '', where=f'line {i}', name=e.get('name', ''), age=e.get('age', ''), group=next((g for g, p in LEX if p.search(what)), 'psychosis or mania'),
                            diagnosis=what or how, text='; '.join(f'{k}: {v}' for k, v in e.items()), url=f'https://www.zooniverse.org/projects/msalmon/hms-nhs-the-nautical-health-service/talk/subjects/{links[page]}'))
    print(f'Seamen\'s hospital: {n} admissions read, {len(out)} flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 8. New Zealand newspapers, 1839-1922 (Papers Past, through the DigitalNZ service that is meant for programs)
# ----------------------------------------------------------------------------------------------------------------------
NEWS_SEARCHES = ['"became insane" voyage', '"became insane" ship', '"went mad" voyage', '"went mad" "on board"', '"insane" "on the voyage"', '"insane" "during the voyage"', '"insane" "on the passage"', '"insane passenger"', '"insane sailor"', '"insane seaman"',
    '"insane captain"', '"insane immigrant"', '"lunatic on board"', '"lunatic" "immigrant ship"', '"mad sailor"', '"mad captain"', '"mad seaman"', '"madman on board"', '"madman at sea"', '"maniac on board"', '"captain" "became insane"', '"captain went mad"',
    '"captain" "out of his mind" ship', '"mate" "became insane"', '"crew" "went mad"', '"religious mania" ship voyage', '"delirium tremens" captain voyage ship', '"raving mad" ship', '"raving mad" voyage', '"lost his reason" voyage', '"lost his reason" ship',
    '"lost her reason" voyage', '"deranged" "on the voyage"', '"temporary insanity" "on board" ship', '"insanity" "surgeon-superintendent"', '"insane" "surgeon superintendent"', '"insane" immigrants ship asylum', '"lunatic asylum" "from the ship"', '"aberration of mind" ship',
    '"unsound mind" "on the voyage"', '"mania" "on the voyage"', '"melancholia" voyage ship', '"violent maniac" ship', '"running amok" ship', '"ran amuck" ship crew', '"hallucinations" ship captain', '"imagined" "the crew" poison captain insane', '"irons" insane sailor',
    '"landed" insane "marine asylum"', '"stowaway" insane', '"coolie ship" insane', '"emigrant ship" insane', '"puerperal mania" ship', '"homesickness" insane voyage', '"adrift" "went mad" boat', '"shipwrecked" "went mad"', '"open boat" "delirious"',
    '"drinking salt water" mad', '"whaler" insane', '"antarctic" insane expedition']
NEWS_WORDS = re.compile(r"\b(?:became|become|becoming|went|gone|going|go|turned|raving|driven|drove (?:him|her|them)|stark|quite|half) (?:\w+ )?(?:insane|mad|crazy|demented)|\binsane\b|\binsanity\b|\blunatic\b|\bmaniac\b|\bmaniacal\b|\bderange[dm]\w*|out of (?:his|her|their) (?:mind|senses)|"
                        r"lost (?:his|her|their) (?:reason|senses)|unsound mind|delirium tremens|(?:religious|puerperal|homicidal|acute|violent) mania|hallucinat\w+|melancholia|demented|unhinged|\bran? am[ou]c?k|running am[ou]c?k|aberration of mind|mental aberration|\bdelusions?\b", re.I)
SHIP_WORDS = re.compile(r"\b(?:ship|ship's|barque|bark|brig|brigantine|schooner|steamer|steamship|vessel|voyage|passage|on board|aboard|captain|capt|crew|sailor|sailors|seaman|seamen|mate|steward|cook|passengers?|immigrants?|emigrants?|stowaway|landed|arrived|overboard|cabin|forecastle|"
                        r"deck|sea|whaler|cutter|boatswain|bo'sun|fireman|irons|surgeon[ -]superintendent|latitude|lat|surgeon)\b", re.I)
def signature(text, at): return re.sub('[^a-z]', '', text[at:at + 160].lower())[:36]
def harvest_nznews():
    f = HARVEST / 'nznews.json'; HARVEST.mkdir(exist_ok=True); recs = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    done = set(recs.get('done', [])); arts = recs.get('articles', {})
    def one(q):
        got = {}
        for page in range(1, 7):
            if out_of_time(): return q, None
            j = get('https://api.digitalnz.org/records.json', params={'text': q, 'page': page, 'per_page': 100, 'and[primary_collection][]': 'Papers Past', 'fields': 'id,title,fulltext,date,landing_url'}, headers=SCRIPT).json()['search']
            for x in j['results']: got[str(x['id'])] = dict(title=x.get('title'), text=re.sub(r'\s+', ' ', x.get('fulltext') or ''), date=str((x.get('date') or [''])[0])[:10], url=x.get('landing_url'))
            if page * 100 >= j['result_count']: break
        return q, got
    for q in [q for q in NEWS_SEARCHES if q not in done]:
        try: q, got = one(q)
        except RuntimeError as e:
            if 'HTTP 403' in str(e): print('New Zealand newspapers: the service is turning this computer away today. Nothing lost: these 60 searches were read for the case table in December 2026.'); break
            print('   skipped', q, '-', e); continue
        if got is not None: arts.update(got); done.add(q)
    f.write_text(json.dumps({'done': sorted(done), 'articles': arts}, ensure_ascii=False), encoding='utf-8'); out = []
    for i, a in arts.items():
        t = a['text']; last = -10 ** 9; n = 0
        if not t or a['date'][:4] > '1922': continue
        for m in NEWS_WORDS.finditer(t):
            if m.start() - last < 450 or n >= 4: continue
            if len({z.lower() for z in SHIP_WORDS.findall(t[max(0, m.start() - 300):m.end() + 300])}) < 3: continue
            last = m.start(); n += 1
            out.append(dict(collection='nznews', key=f'nz {i} {signature(t, m.start())}', ref=a['title'], date=a['date'], where='', name='', age='', group='newspaper', diagnosis=m.group(0), text=t[max(0, m.start() - 600):m.end() + 900], url=a['url']))
    print(f'New Zealand newspapers: {len(done)} of {len(NEWS_SEARCHES)} searches done, {len(arts)} articles, {len(out)} passages flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 9. Logs, diaries and letters typed up by volunteers on FromThePage. More are finished every month
# ----------------------------------------------------------------------------------------------------------------------
FTP_LOGS = ['ships-logs-collection', 'logbooks-and-journals', 'whaling-logs', 'young-australia-shipboard-diary', 'fanny-trundle-diary', 'william-hamilton-diary', 'a-diary-and-journal-from-the-second-grinnell-expedition', 'antarctic-journals',
            'journal-of-hezekiah-starbuck-1770-1775', 'diary-kept-on-board-the-ship-general-hancock-1778-july-september', 'post-boy-log-book', 'parma-diary', 'oriana-diary', 'log-books', 'ships-and-ports', 'jeffrey-protector-diary']
FTP_OTHER = ['travel-diaries-and-journals', 'william-morley-punshon-travel-diaries', 'early-victoria-diaries', 'travel-diaries-transcribe-a-thon', 'john-pentecost-diary-1882', 'emily-caroline-creaghe-diary-22-dec-1882-5-sept-1883', 'dr-john-shackford-grouard-medical-record-book',
             'colonial-secretary-s-inwards-correspondence-s5253', 'correspondence-1879', 'colonial-secretary-s-correspondence']
DIARY_WORDS = re.compile(r"\b(?:insan\w*|lunat\w*|lunac\w*|mad(?:ness|man)?\b(?!\s*(?:-|e\b|\[))|craz[ey]\w*|derang\w*|lo?u+ne?y\b|out of (?:his|her|their) (?:mind|head|senses)|(?:lost|deprived of|bereft of) (?:his |her )?(?:reason|senses)|melanchol\w*|deliri\w*|epilep\w*|convuls\w*|fits\b|a fit\b|"
                         r"strai(?:t|ght)[ -]?(?:jacket|waistcoat)|asylum|raving|dement\w*|hallucinat\w*|unsound mind|idiot\w*|imbecil\w*|mental\w*|monoman\w*|mania\w*|hypoc\w*|the horrors|bewitch\w*)\b", re.I)
def harvest_volunteers():
    folder = HARVEST / 'volunteers'; folder.mkdir(parents=True, exist_ok=True); works = {}; refused = []
    for c in FTP_LOGS + FTP_OTHER:
        try: j = get('https://fromthepage.com/iiif/collection/' + c, headers=SCRIPT).json()
        except RuntimeError as e:
            if 'HTTP 403' not in str(e): print('   skipped', c, '-', e); continue
            refused.append(c)
            if len(refused) == 3 and not works: print('Volunteers: FromThePage is turning this computer away today. Nothing lost: everything that was there in December 2026 has been read for the case table.'); return []
            continue
        for m in j.get('manifests') or [m for m in j.get('members', []) if m.get('@type') == 'sc:Manifest']: works[re.search(r'/iiif/(\d+)/', m['@id']).group(1)] = (c, m.get('label'))
    known = HERE / 'data' / 'volunteer_volumes.txt'; listed = set(known.read_text().split()) if known.exists() else set(); seen = set() if EVERYTHING else set(listed)
    print(f'Volunteers: {len(works)} volumes and letters listed, {sum(1 for w in works if w not in seen)} of them new' + (f'. FromThePage refused {len(refused)} of the {len(FTP_LOGS + FTP_OTHER)} collections' if refused else ''), flush=True); n = [0]
    works = {i: w for i, w in works.items() if i not in seen or w[0] in FTP_LOGS}                       # logbooks are looked at again, because more pages get typed up
    def one(w):
        i, (c, label) = w; f = folder / f'{i}.txt'
        if not f.exists() or (SEARCH_AGAIN and c in FTP_LOGS):
            if out_of_time(): return []
            try: f.write_text(get(f'https://fromthepage.com/iiif/{i}/export/plaintext/verbatim', headers=SCRIPT).text, encoding='utf-8')
            except RuntimeError as e:
                if '404' in str(e): f.write_text('', encoding='utf-8')
                return []
            n[0] += 1
            if n[0] % 500 == 0: print(f'   {n[0]} downloaded', flush=True)
        t = re.sub(r'\s+', ' ', f.read_text(encoding='utf-8')); out = []; last = -10 ** 9
        for m in DIARY_WORDS.finditer(t):
            if m.start() - last < 350: continue
            near = t[max(0, m.start() - 300):m.end() + 320]
            if c not in FTP_LOGS and len({z.lower() for z in SHIP_WORDS.findall(near)}) < 2: continue
            last = m.start(); d = re.findall(r'\b1[678]\d\d\b|\b19[01]\d\b|\b192[0-2]\b', t[max(0, m.start() - 4000):m.start() + 500])
            out.append(dict(collection='volunteers', key=f'ftp {i} {signature(t, m.start())}', ref=label, date=d[-1] if d else '', where=f'{100 * m.start() / max(1, len(t)):.0f}% of the way through', name='', age='', group='diary, log or letter', diagnosis=m.group(0),
                            text=t[max(0, m.start() - 600):m.end() + 900], url=f'https://fromthepage.com/display/read_all_works?work_id={i}'))
        return out
    with ThreadPoolExecutor(5) as ex: out = [x for r in ex.map(lambda w: _safe(one, w), works.items()) for x in r]
    seen |= listed | {i for i in works if (folder / f'{i}.txt').exists()}; known.write_text('\n'.join(sorted(seen, key=int)) + '\n')
    print(f'Volunteers: {len(out)} passages flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 10. Dutch East India Company, 1602-1799: 4.8 million scans of handwriting, read by machine by the GLOBALISE project
# ----------------------------------------------------------------------------------------------------------------------
DUTCH = [r"[ck]ran[ckg]{1,3}h?[sz]{1,2}[iy]n|[sz]inn?e?lo{1,2}[sz]|dol[sz]{1,2}in|dol+[ -]?h[uy][iyjs]|on[td][sz]inn|u[iyj]{1,2}[td]{1,2}[sz]{1,2}inn",
         r"r[ae]{1,2}[sz]en[dt] (mens|kerel|dol|geworden)|ra{1,2}[sz]ern[iyj]|(ph|f)ren[ei][sz]i|(ph|f)ren[ei]ti|m[ea]l[ae]n[ck]{1,2}h?[oe]l",
         r"(gek|geck|dol|mal|rasent|ra[sz]end) (geworden|gewo[ro]d)|insania|lunat|deliri|delireer|[iyj]{0,2}lhoof",
         r"(niet|noch|nog) (wel|regt|recht) ?(bij|by|b[iyj]{1,2}) (s[iyj]{1,2}n|z[iyj]{1,2}n|haar|haer|de)? ?[sz]innen|bu[iyj]{0,2}ten (s[iyj]{1,2}n|z[iyj]{1,2}n|haar|haer|alle)? ?([sz]innen|verstand)|"
         r"(berooft|beroofd|gekrenkt|gekrenckt|onts[ae]t) van (sijn|zijn|syn|zyn|haar|haer|alle)? ?(verst|[sz]in)|[sz]innen (is |was )?(beroofd|berooft|gekrenkt)|verstand (berooft|beroofd|quijt|quyt|gekren|verloo|ontst)"]
DUTCH_HINT = re.compile('kran|cran|inlo|innlo|inelo|innelo|dol|sinn|zinn|ras|raz|raes|raez|raaz|raas|fren|phren|melan|malan|melen|malen|geword|gewood|gewod|insania|lunat|delir|lhoof|l hoof|verst|beroof|gekren|ontset|ontsat')      # every pattern above needs one of these; looking for them first is ten times quicker
DUTCH_SEA = re.compile(r"\b(schip\w*|scheep\w*|boo?r[dt]|matroo\w*|bootsg\w*|bosschiet\w*|bosschijt\w*|stuurma\w*|stierma\w*|onderstuur\w*|opperstuur\w*|schipper\w*|sieken?troost\w*|bod[eo]m|zeer?e?ijs|fluijt\w*|konstap\w*|constap\w*|botteli\w*|kajuit\w*|quartierme\w*|uijtgevaren|uytgevaren|"
                       r"overboo?r[dt]|kok|coc?q|jonge[n]?|zeevar\w*|varend\w*|chirurg\w*|derdewaa?k|zee|hooploper|oploper|adelborst|soldaa?e?[dt]\w*|corporaal|sergeant|seylmaker|timmerman|krankbes\w*)\b", re.I)
DUTCH_ACT = re.compile(r"\b(hosp\w*|zieken?hui\w*|sieken?hui\w*|opgeslo\w*|vast ?ge[sz]\w*|geboei\w*|boeij\w*|ketting\w*|gesprongen|spron\w*|verdron\w*|overleden|gestorven|repatri\w*|patria|nederl\w*|vaderl\w*|gevange\w*|gequets?t|vermoord|gestoken|geslagen|dood|doot|gecureert|genesen|"
                       r"hersteld|ontslagen|afgezet|onbequaam|impotent)\b", re.I)
DUTCH_PAGE = re.compile(rb"NL-HaNA_1\.04\.02_\w+?_\d{4}")
DUTCH_HEAD = re.compile(r"\b[Vv]an (?:de |'t )?([A-Z][\w']+(?: [A-Z][\w']+){0,3})\s*,?\s*(?:onder dato|den|de dato|d'?o)\b[^\n]{0,40}?(1[67]\d\d)")
def _dutch_words(s):
    s = re.sub(r'[^a-z ]', ' ', s.lower().replace('ij', 'y').replace('ck', 'k').replace('gh', 'g')); return {w[:7] for w in re.sub(r'(.)\1', r'\1', s).split() if len(w) > 4}
def harvest_voc():
    import bisect
    from collections import Counter, defaultdict
    folder = HARVEST / 'voc'; folder.mkdir(parents=True, exist_ok=True)
    files = [x['dataFile'] for x in get('https://dataverse.nl/api/datasets/:persistentId/', params={'persistentId': 'doi:10.34894/50ZYWS'}, headers=SCRIPT).json()['data']['latestVersion']['files'] if x['dataFile']['filename'].endswith('.txt')]
    print(f"Dutch East India Company: {len(files)} files, {sum(x['filesize'] for x in files) / 1e9:.1f} GB. The first run downloads them all", flush=True)
    def fetch(x):
        p = folder / x['filename']
        if not out_of_time() and not (p.exists() and p.stat().st_size): p.write_bytes(get(f"https://dataverse.nl/api/access/datafile/{x['id']}", headers=SCRIPT).content)
        return []
    with ThreadPoolExecutor(8) as ex: list(ex.map(lambda x: _safe(fetch, x), files))
    if subprocess.run('which rg', shell=True, capture_output=True).returncode: subprocess.run('apt-get -qq install -y ripgrep', shell=True, capture_output=True)   # a fast text searcher
    hits = defaultdict(list)
    for p in DUTCH:
        r = subprocess.run(['rg', '-o', '-i', '-b', '--no-unicode', '--no-heading', '--no-line-number', '-g', '*.txt', '-e', p, str(folder)], capture_output=True).stdout.decode('utf-8', 'replace')
        for l in r.split('\n'):
            m = re.match(r'^(.*?\.txt):(\d+):(.*)$', l)
            if m: hits[m[1]].append((int(m[2]), m[3]))
    clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'#\+ ---|NL-HaNA_1\.04\.02_\w+?_\d{4}\w*(\.xml)?|„|¬|#\+', '', s)).strip()
    years = re.compile(r'\b1[67]\d\d\b'); found = []
    for f, h in hits.items():
        b = Path(f).read_bytes(); marks = [(m.start(), m.group(0).decode()) for m in DUTCH_PAGE.finditer(b)]; pos = [a for a, _ in marks]; last = -9999; all_years = Counter(years.findall(b.decode('utf-8', 'replace')))
        for o, w in sorted(h):
            if o - last < 500: continue
            near = b[max(0, o - 260):o + 300].decode('utf-8', 'replace'); s = len({x.lower()[:6] for x in DUTCH_SEA.findall(near)}); a = len({x.lower()[:6] for x in DUTCH_ACT.findall(near)})
            if not s: continue
            last = o; i = bisect.bisect_right(pos, o) - 1; page = marks[i][1] if i >= 0 else Path(f).stem; wide = b[max(0, o - 14000):o + 14000].decode('utf-8', 'replace'); y = Counter(years.findall(wide)).most_common(1)
            y = y[0][0] if y and y[0][1] >= 2 else (all_years.most_common(1)[0][0] if all_years else ''); head = DUTCH_HEAD.findall(wide[:14600])
            found.append((2 * s + a, page, w, y, head[-1][0] if head else '', clean(b[max(0, o - 750):o + 850].decode('utf-8', 'replace')), _dutch_words(clean(near))))
    found.sort(key=lambda r: (-r[0], r[1])); keep = []; index = defaultdict(set)          # the same letter was copied out for several chambers of the company: keep one
    for r in found:
        c = Counter(j for g in r[6] for j in index[g]); twin = next((j for j, n in c.most_common(6) if n / max(1, len(keep[j][0][6] | r[6])) > 0.42), None)
        if twin is not None: keep[twin][1].append(r[1]); continue
        keep.append((r, []))
        for g in r[6]: index[g].add(len(keep) - 1)
    from read_handwriting import already_read
    read = already_read(); out = []
    for r, copies in keep:
        page = next((p for p in [r[1]] + copies if f'voc {p}' in read), r[1]); inv = re.search(r'1\.04\.02_(\w+?)_\d{4}$', page)      # if any copy has been read, the story has been read
        out.append(dict(collection='voc', key=f'voc {page}', ref=f"company papers{', from ' + r[4] if r[4] else ''}", date=r[3], where=page + (f' (and {len(copies)} copies)' if copies else ''), name='', age='', group='company papers, in Dutch', diagnosis=r[2], text=r[5],
                        url=f'https://www.nationaalarchief.nl/onderzoeken/archief/1.04.02/invnr/{inv[1]}/file/{page}' if inv else 'https://www.nationaalarchief.nl/onderzoeken/archief/1.04.02'))
    print(f'Dutch East India Company: {len(found)} passages with a ship or sailor near by, {len(out)} separate stories'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 11. Dutch West India Company and the Guianas, 1621-1806: another million scans read by machine (Zenodo 11209325, CC BY 4.0)
# ----------------------------------------------------------------------------------------------------------------------
WEST = {'1.05.01.01': 'first West India Company', '1.05.01.02': 'second West India Company', '1.05.02': 'Council of the Colonies', '1.05.03': 'Society of Suriname', '1.05.05': 'Society of Berbice', '1.05.06': 'scattered West Indian papers',
        '1.05.21': 'Essequibo, Demerara and Berbice (originals in Georgetown)', '2.01.28.01': 'committee for the colonies in Guinea and America', '2.01.28.02': 'council for the American possessions'}
def zipped_texts(z):
    """each text file in a zip, and in the zips inside it, without unpacking hundreds of thousands of little files"""
    import io, zipfile
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if n.lower().endswith('.zip'): yield from zipped_texts(io.BytesIO(f.read(n)))
            elif n.lower().endswith('.txt'): yield n, f.read(n)

def harvest_west():
    from collections import Counter
    words = re.compile('|'.join(DUTCH).replace('lunat', r'\blunati[ceq]').replace('[iyj]{0,2}lhoof', r'[iy]j?l ?hoof'), re.I); years = re.compile(r'\b1[67]\d\d\b|\b180\d\b'); out = []; total = 0; (HARVEST / 'west').mkdir(parents=True, exist_ok=True)
    for a, what in WEST.items():
        z = HARVEST / 'west' / f'{a}.zip'
        if not z.exists():
            if out_of_time(): break
            print(f'{what}: downloading ...', flush=True); got = get(f'https://zenodo.org/api/records/11209325/files/HTR%20results%20{a}%20TXT.zip/content', headers=SCRIPT, timeout=900).content; z.write_bytes(got)
        text = {}
        for n, raw in zipped_texts(z):
            m = re.search(r'NL-HaNA_[\d.]+_([^/\\]+?)_(\d{4})\.txt$', n)
            if m: text[(m[1], int(m[2]))] = re.sub(r'\s+', ' ', raw.decode('utf-8', 'replace').replace('„', '').replace('¬', '').replace('&amp;', '&'))
        if not text: print(f'   {what}: no pages in the download. The archive may have changed how it packs them: look at {z}', flush=True); continue
        total += len(text); print(f'   {what}: {len(text)} pages', flush=True)
        for (inv, n), t in sorted(text.items()):
            if not DUTCH_HINT.search(t.lower()): continue
            m = next((m for m in words.finditer(t) if not re.search(r'[ao]lhoof|xhoof', t[max(0, m.start() - 1):m.end()], re.I)), None)
            if not m: continue
            whole = text.get((inv, n - 1), '')[-700:] + ' // ' + t + ' // ' + text.get((inv, n + 1), '')[:700]; at = whole.index(' // ') + 4 + m.start(); y = Counter(y for k in range(n - 10, n + 11) for y in years.findall(text.get((inv, k), ''))).most_common(1); page = f'NL-HaNA_{a}_{inv}_{n:04d}'
            out.append(dict(collection='west', key=f'west {page}', ref=what, date=y[0][0] if y else '', where=page, name='', age='', group='company papers, in Dutch', diagnosis=m[0], text=whole[max(0, at - 750):at + 850], url=f"https://www.nationaalarchief.nl/onderzoeken/archief/{a}/invnr/{inv.split('_')[0]}/file/{page}"))
    print(f'Dutch West India Company and the Guianas: {total} pages searched, {len(out)} flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 12. State Library of South Australia: emigrants' diaries, whaling logs and company letters with typed transcripts
# ----------------------------------------------------------------------------------------------------------------------
def harvest_diaries():
    try: from pypdf import PdfReader
    except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pypdf'], check=True); from pypdf import PdfReader
    folder = HARVEST / 'diaries'; folder.mkdir(parents=True, exist_ok=True); guide = get('https://guides.slsa.sa.gov.au/transcripts/shipboard').text; out = []
    records = list(dict.fromkeys(re.findall(r'catalog\.slsa\.sa\.gov\.au/record=(b\d+)', guide))); print(f'South Australian diaries: {len(records)} listed', flush=True)
    def one(b):
        page = get(f'https://www.catalog.slsa.sa.gov.au/record={b}~S1').text; t = re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', page))); title = re.search(r'Title (.{4,120}?) (?:Dates|Publication|Connect)', t); found = []
        for u in dict.fromkeys(re.findall(r'https?://[^"\'<> ]*?transcript[^"\'<> ]*?\.pdf', page, re.I)):
            name = u.rsplit('/', 1)[1][:-4]; f = folder / (name + '.txt')
            if not f.exists():
                if out_of_time(): return found
                f.write_text(' '.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(get(u).content)).pages), encoding='utf-8')
            x = re.sub(r'\s+', ' ', f.read_text(encoding='utf-8')); last = -10 ** 9
            for m in DIARY_WORDS.finditer(x):
                if m.start() - last < 350: continue
                last = m.start(); d = re.findall(r'\b1[78]\d\d\b|\b190\d\b', x[max(0, m.start() - 6000):m.start() + 500])
                found.append(dict(collection='diaries', key=f'slsa {name} {signature(x, m.start())}', ref=title[1] if title else name, date=d[-1] if d else '', where=f'{100 * m.start() / max(1, len(x)):.0f}% of the way through', name='', age='', group='diary, log or letter', diagnosis=m.group(0), text=x[max(0, m.start() - 600):m.end() + 900], url=u))
        return found
    with ThreadPoolExecutor(3) as ex: out = [x for r in ex.map(lambda b: _safe(one, b), records) for x in r]
    print(f'South Australian diaries: {len(out)} passages flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
# 13. Old Bailey Proceedings, 1674-1913: the project's own open dataset (University of Sheffield, CC BY-NC 4.0)
# ----------------------------------------------------------------------------------------------------------------------
TRIAL_MAD = re.compile(r"\b(insan\w*|lunat\w*|lunac\w*|derang\w*|(?:of )?unsound mind|madness|mad ?man|(?:gone|went|was|quite|raving|like|completely|thought him) mad|out of his (?:mind|senses|head)|not in his (?:right )?(?:mind|senses)|delusions?|hallucinat\w*|deliri\w*|(?:mono)?mania\w*|"
                       r"epilep\w*|raving|imbecil\w*|strange in his \w+|wrong in his (?:mind|head)|bewitch\w*|bedlam|bethlem|asylum|right mind|right senses|crazy|crazed)\b", re.I)
TRIAL_SEA = re.compile(r"\b(ship|vessel|barque|bark|brig|schooner|steamer|steamship|ss\.|chief mate|second mate|first mate|seam[ae]n|sailors?|voyage|on board|aboard|crew|forecastle|mariner|boatswain|high seas|at sea|bound for|bound to|bunk|sailed|lascars?|man-of-war|marines?|stoker|royal navy)\b", re.I)
SEAFARER = re.compile(r"\b(seam[ae]n|sailors?|mariners?|master of (?:a|the) (?:ship|vessel|brig|barque|schooner)|captain in the merchant|merchant service|ship'?s (?:cook|steward|fireman|carpenter|surgeon|captain|doctor)|shipmaster|(?:chief|second|first|third) mate|boatswain|lascar|man-of-war|royal navy|h\.?m\.?s\.?|marine)\b", re.I)
AFLOAT = re.compile(r"\b(?:to|at|from) sea\b|\bvoyages?\b|\bpaid off\b|\bon board\b|\baboard\b", re.I)
SIGNS = re.compile(r"\b(?:(?:talk|laugh|speak|mutter|sing)(?:ed|ing) to himself|hear(?:d|ing)? (?:\w+ )?voices?|(?:going|wanted|wished|tried|trying|meant) to (?:poison|kill|murder|smother|drown) him|poison(?:ed|ing)? (?:\w+ )?(?:his|my|the) (?:food|coffee|tea|soup|water)|(?:people|crew|men|they|all hands) (?:were|was|are) (?:all )?(?:after|following|against) (?:him|me)|"      # signs that nobody in court called madness
                   r"devil (?:told|tempted|was in|had)|(?:God|Almighty|Lord) (?:told|sent|commanded)|vacant stare|wild(?:ly)? (?:look|expression|eyes?|stare)|looked (?:very )?wild|strange manner|acted strange\w*|sun ?-?stroke|brain fever|visions|ghosts?|apparitions?|haunted)\b", re.I)
def _trials_in(job):
    path, name = job; import zipfile
    out = []; x = zipfile.ZipFile(path).read(name).decode('utf-8', 'replace')
    for d in x.split('<div1 ')[1:]:
        head, _, body = d.partition('>')
        if 'trialAccount' not in head: continue
        low = body.lower(); found = 'noncomposmentis' in low or 'value="insan' in low
        t = re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', body))).strip()
        mad = list(TRIAL_MAD.finditer(t)); sea = [m.group(0).lower() for m in TRIAL_SEA.finditer(t)]; at_sea = len(sea) >= 8 and len(set(sea)) >= 4; men = len(SEAFARER.findall(t))
        if not (found and (men or len(sea) >= 3) or men and (len(mad) >= 2 or mad and men + len(AFLOAT.findall(t)) >= 3) or at_sea and (len(mad) >= 2 or SIGNS.search(t))): continue
        spans = [[0, 260]]
        for m in sorted(mad + list(SIGNS.finditer(t)), key=lambda m: m.start()):
            a, b = max(0, m.start() - 160), m.end() + 240
            if a <= spans[-1][1] + 40: spans[-1][1] = max(spans[-1][1], b)
            else: spans.append([a, b])
        i = re.search(r'id="([^"]+)"', head)[1]
        out.append(dict(collection='trials', key='ob ' + i, ref='Old Bailey Proceedings', date=f'{i[1:5]}-{i[5:7]}-{i[7:9]}', where='', name='', age='', group='trial', diagnosis=mad[0].group(0) if mad else 'insane (verdict)' if found else 'signs only', text=' ... '.join(t[a:b] for a, b in spans)[:2700] + ' ... ' + t[-260:], url='https://www.oldbaileyonline.org/record/' + i))
    return out
def harvest_trials():
    import zipfile
    from multiprocessing import Pool
    HARVEST.mkdir(exist_ok=True); z = HARVEST / 'oldbailey.zip'
    if not z.exists():
        print('Old Bailey: downloading 0.3 GB', flush=True); z.write_bytes(get('https://ndownloader.figshare.com/files/7979134', headers=SCRIPT, timeout=600).content)
    names = [n for n in zipfile.ZipFile(z).namelist() if n.endswith('.xml') and 'sessionsPapers' in n]
    with Pool() as pool: out = [x for r in pool.imap(_trials_in, [(z, n) for n in names], chunksize=16) for x in r]
    print(f'Old Bailey: {len(names)} sessions, {len(out)} trials flagged'); return out

# ----------------------------------------------------------------------------------------------------------------------
JOBS = {'whaling': harvest_whaling, 'voyages': harvest_voyages, 'typed': harvest_typed, 'navy': harvest_navy, 'books': harvest_books, 'volunteers': harvest_volunteers, 'nznews': harvest_nznews,
        'hospital': harvest_hospital, 'diaries': harvest_diaries, 'catalogue': lambda: flag_catalogue(harvest_catalogue()), 'voc': harvest_voc, 'west': harvest_west, 'trials': harvest_trials}
FIELDS = ['collection', 'key', 'ref', 'date', 'where', 'name', 'age', 'group', 'diagnosis', 'text', 'url', 'lat', 'lon']

def save(path, rows):
    FOUND.mkdir(exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, FIELDS, extrasaction='ignore', restval=''); w.writeheader(); w.writerows(rows)

GROWING = ('volunteers', 'diaries', 'catalogue')
def main():
    global DEADLINE, EVERYTHING
    a = argparse.ArgumentParser(description="Search ships' records for madness.")
    a.add_argument('--only', choices=JOBS, help='run one collection, from the beginning'); a.add_argument('--everything', action='store_true', help='run every collection from the beginning, including what has been read'); a.add_argument('--minutes', type=float, help='stop after this long')
    a = a.parse_args(); DEADLINE = time.time() + a.minutes * 60 if a.minutes else None; EVERYTHING = a.everything or bool(a.only)
    for name, job in JOBS.items():
        if a.only and a.only != name or not EVERYTHING and name not in GROWING: continue
        if out_of_time(): print('Out of time before', name); break
        try: rows = job()
        except Exception as e: print(f'{name}: could not finish ({e})'); continue
        if rows: save(FOUND / f'flagged_{name}.csv', rows)
    from read_handwriting import gather
    print(); gather()

if __name__ == '__main__': main()

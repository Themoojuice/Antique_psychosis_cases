#!/usr/bin/env python3
"""
Build data/cases.csv: one row per person per ship, merged from every source.

    python build_table.py

Reads   data/catalogue_entries.csv   National Archives text of every entry kept (Open Government Licence v3.0)
        data/voyages.csv             every surgeon's journal, with sailing date and convict numbers where known
        coding/*                     reading notes: how each entry was scored, and a summary in our own words
        coding/added_*.tsv           cases added since, one file per source; the scraper appends to added_by_machine.tsv
        coding/case_ids.tsv          which case has which number, so that a case keeps its number as the table grows
Writes  data/cases.csv, data/clusters.csv, data/followup.csv, the case counts in data/voyages.csv, coding/read_already.txt
"""
import csv, importlib.util, re, sys
from collections import Counter, defaultdict
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent; DATA, CODING = HERE / 'data', HERE / 'coding'
COLS = ['case_id', 'name', 'sex', 'age', 'role', 'ship', 'service', 'voyage', 'year', 'onset', 'onset_basis', 'day_of_voyage', 'ill_until', 'days_ill', 'place', 'lat', 'lon',
        'diagnosis', 'group', 'psychosis', 'features', 'cause', 'treatment', 'restraint', 'outcome', 'followup', 'self_harm', 'family_history', 'earlier_episode', 'doubted', 'people',
        'detail', 'summary', 'sources', 'n_entries', 'coded_by', 'url']
CLINICAL = {'psychosis or mania': 0, 'puerperal': 1, 'epilepsy with psychosis': 2, 'melancholia': 3, 'nostalgia': 4, 'feigned or doubted': 5, 'alcohol': 6, 'delirium': 7,
            'hysteria or functional': 8, 'nervous debility': 9, 'epilepsy or seizures': 10, 'heat': 11, 'intellectual disability or dementia': 12, 'other neurological': 13, 'infant convulsions': 14, 'unclear': 15, '-': 15, '': 16}

def tsv(p):
    with p.open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def table(p):
    with p.open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f))
def module(p):
    s = importlib.util.spec_from_file_location(p.stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def day(s):
    try: return date.fromisoformat(s)
    except (TypeError, ValueError): return None

# ------------------------------------------------------------------ who someone is
FEMALE = set('''mary ann anne anna margaret elizabeth eliza catherine catharine katherine bridget jane sarah ellen hannah susan susanna susannah maria martha harriet harriott charlotte rose rosanna honora
honor judith julia caroline agnes isabella esther emma lucy rebecca rachel sophia priscilla winifred matilda louisa amelia alice grace janet jessie lydia betsy betsey biddy kitty nancy peggy celia christiana dorothy fanny
georgina helen henrietta joanna johanna kate letitia marian mercy nora phoebe ruth theresa ursula selina lavinia euphemia barbara abigail adelaide cecilia clara deborah diana dinah eleanor elinor emily flora jean jemima
keziah leah naomi penelope rhoda sabina tabitha margarette maryann hester bessy polly molly maryanne thankful philadelphia rosannah margt eliz marianne lucinda sally honoria jannet elisabeth elen bidy cath christian ester susanah marie'''.split())
def sex_of(name, role, service, given=''):
    if given: return given
    n = name.lower(); r = role.lower()
    if re.search(r'\b(mrs|miss|woman|women|girl|widow)\b', n) or re.search(r"wife|woman|widow|servant girl|matron|housemaid", r) or re.match(r"[a-z']+ wife\b", n): return 'F'
    if re.search(r'\b(mr|lieut\w*|capt\w*|rev|dr|sir|lord|sergeant|corporal|private)\b', n) or re.search(r'seaman|marine|soldier|private|sergeant|corporal|officer|stoker|mate|master|cook|carpenter|midshipman|surgeon|gunner|steward|boy\b', r): return 'M'
    first = re.sub(r'[^a-z ]', '', n).split()
    if first and first[0] in FEMALE: return 'F'
    if service == 'female convict ship' and re.search('convict|prisoner', r) and first: return 'F'
    return 'M' if first and len(first[0]) > 1 and 'child' not in n and 'infant' not in n and first[0] not in ('a', 'the', 'case', 'no', 'folio') else ''
ROLES = [('child', r"child|infant|\bson of|daughter|baby|'s son"), ('family of the guard', r"wife of|'s wife|wife\b|soldier.?s wom|widow of"), ('convict', r'convict|prisoner(?! of war)|exile|transport for|sentence|hulk'),
         ('emigrant', r'emigrant|settler|passenger|free wom|servant|labourer|free settler|steerage'), ('marine', r'marine|\brm\b|\brma\b|royal artillery'),
         ('guard', r'private|soldier|sergeant|serjeant|corporal|drummer|guard|regiment|regt|\bfoot\b|fusilier|bandsman'),
         ('officer', r'lieut|captain|commander|admiral|\bmaster\b(?!.?s mate| at arms)|paymaster|purser|surgeon|midshipman|engineer|chaplain|clerk|officer|naval cadet|navigat|instructor|overseer|consul|governor|attorney'),
         ('crew', r"seaman|landsman|landman|seamen|sailor|boatswain|bosun|quarter.?master|carpenter|cook|steward|stoker|sail.?maker|gunner|\bboy\b|captain of|coxswain|cooper|rope|shipwright|armourer|caulker|painter|yeoman|petty|mate|krooman|kroo|seedie|leading|ordinary|able|supernumerary|crew|blacksmith|barber|butcher|tailor|musician|bugler|rating|boatsteerer|harpooner|greenhand|blacksmith|plumber|ship.s police|master at arms|signalman|fireman")]
PLAIN = {'crew', 'officer', 'soldier', 'passenger', 'emigrant', 'convict', 'slave', 'indentured labourer', 'labourer', 'marine', 'guard', 'child', 'company official', 'civilian', 'dockyard worker', 'clergyman', 'shipowner'}
def role_of(text, service=''):
    t = (text or '').lower()
    if t in PLAIN: return t
    for r, p in ROLES:
        if re.search(p, t): return r
    return ''
PLACE = re.compile(r"taken ill (?:at|in|on|off|near)\s+(?!sea\b)([A-Z\[][\w'’\[\]? ]+?)(?=[;,.]|$)")
def outcome_of(text, off):
    t = ((off or '') + ' || ' + (text or '')).lower(); o = (off or '').lower()
    if re.search(r'\bdied|\bdead\b|death on', o) or re.search(r'(?:^|[;,.]\s*)(?:he |she )?(?:died|dead|expired)\b', t): return 'died'
    if re.search(r'asylum|lunatic|bedlam|hoxton', t): return 'asylum'
    if re.search(r'invalid', t): return 'invalided'
    if re.search(r'hospital|sick quarters|haslar|infirmary', o) or re.search(r'(?:sent|discharged|transferred|removed)[^.;]{0,60}(?:hospital|sick quarters)', t): return 'landed to hospital'
    if re.search(r'cured|well\b|recovered|to duty|convalescent|relieved|\bduty\b|to (?:his |her )?berth', t): return 'recovered'
    if re.search(r'england|passage home|sent home', o): return 'sent home'
    return ''
def surname(n):
    n = re.sub(r'\b\d+(?:st|nd|rd|th)\b|\balias\b.*$', '', n); n = re.sub(r"\(.*?\)|\[.*?\]", lambda m: re.sub(r'[\[\]()?]', '', m.group(0)) if len(m.group(0)) < 20 else '', n)
    w = [x for x in re.sub(r"[^A-Za-z' -]", '', n).split() if x.lower().strip('.') not in ('mr', 'mrs', 'miss', 'lieut', 'lieutenant', 'captain', 'capt', 'dr', 'sergeant', 'private', 'corporal', 'lord', 'sir', 'the', 'a', 'case', 'no', 'junior', 'senior', 'esquire', 'esq', 'st', 'nd', 'jun', 'sen')]
    return (w[0][0].lower() if len(w) > 1 else '', w[-1].lower()) if w else ('', '')
def same(a, b):
    """same journal, same surname (allowing for spelling), same initial, ages within two years"""
    if '[' in a['name'][:1] or '[' in b['name'][:1] or 'not named' in a['name'] + b['name']: return False
    (i1, s1), (i2, s2) = surname(a['name']), surname(b['name'])
    if not s1 or not s2 or len(s1) < 3 or len(s2) < 3: return False
    if a.get('people', 1) != 1 or b.get('people', 1) != 1: return False
    if i1 and i2 and i1 != i2: return False
    if SequenceMatcher(None, s1, s2).ratio() < 0.8: return False
    if s1 == s2 and len(a['onset']) == 10 and a['onset'] == b['onset']: return True
    try: return abs(float(a['age']) - float(b['age'])) <= 2
    except (ValueError, TypeError): return True

# ------------------------------------------------------------------ gather rows
def row(**k):
    d = dict.fromkeys(COLS, ''); d.update(people=1, n_entries=1, coded_by='read', psychosis=0, sources='', journal='', key=''); d.update({a: b for a, b in k.items() if b is not None}); return d

def main():
    voyages = {v['ref']: v for v in table(DATA / 'voyages.csv')}
    def journal_of(ref):
        p = ref.split(' f.')[0].split('/')
        for k in range(len(p), 1, -1):
            if '/'.join(p[:k]) in voyages: return '/'.join(p[:k])
        return '/'.join(p[:3])
    rows = []; F = {'restraint': 'R', 'self_harm': 'S', 'earlier_episode': 'P', 'family_history': 'F', 'doubted': 'D'}
    def flags(s): return {k: 1 for k, c in F.items() if c in s}
    # --- journals described in the National Archives' catalogue
    codes = {c['entry']: c for c in tsv(CODING / 'codes_catalogue.tsv')}
    for e in table(DATA / 'catalogue_entries.csv'):
        c = codes[e['entry']]; j = journal_of(e['ref']); v = voyages.get(j, {})
        head = re.split(r'disease|sick or hurt|hurt or', e['text'], maxsplit=1, flags=re.I)[0][:220]; role = role_of(e['role_text']) or role_of(re.sub(r'^Folios?[^:]*:', '', head))
        name = re.sub(r'^(?:Folios?\b.*?:\s*|case\s*no\.?\s*\d+[a-z]?\s*[,:]?\s*)', '', e['name'], flags=re.I); y = re.search(r'\d{4}', e['on_list'] or e['date'])
        place = PLACE.search(e['text'])
        rows.append(row(key=e['entry'], name=name if name else '[not named]', sex=sex_of(name, e['role_text'], v.get('service', ''), e.get('sex', '')), age=e['age'], role=role, ship=v.get('ship', ''), service=v.get('service', ''), journal=j,
                        year=y.group() if y else '', onset=e['on_list'], onset_basis='put on sick list' if e['on_list'] else 'dates of the journal', ill_until=e['off_list'], place=place.group(1).strip(' []') if place else '',
                        diagnosis=e['diagnosis'], group=c['group'], psychosis=int(c['psychosis'] or 0), features=c['features'], cause=c['cause'], summary=c['summary'],
                        outcome=c['outcome'] if c['outcome'] not in ('', '-') else outcome_of(e['text'], e['off_text']), detail='B' if len(e['text']) > 330 else 'C', sources=f"{e['ref']} f.{e['folio']}", url=e['url'],
                        coded_by=c['coded_by'], people='several' if 'C' in c['flags'] else 1, **flags(c['flags'].replace('C', ''))))
    for e in tsv(CODING / 'catalogue_extra.tsv'):
        j = journal_of(e['entry']); v = voyages.get(j, {}); y = v.get('year', '')
        rows.append(row(key=e['entry'], name=e['name'], sex=e['sex'], age=e['age'], role=role_of(e['role']) or e['role'], ship=v.get('ship', ''), service=v.get('service', ''), journal=j, year=y, onset_basis='dates of the journal', diagnosis=e['diagnosis'],
                        group=e['group'], psychosis=int(e['psychosis']), features=e['features'], cause=e['cause'], outcome=e['outcome'], summary=e['summary'], detail='C', sources=e['entry'], url=v.get('url', ''),
                        people='several' if 'C' in e['flags'] else 1, **flags(e['flags'])))
    n_cat = len(rows)
    # --- the other hand-read sources
    def add(r, service, source, url):
        got = dict(name=r.get('name', ''), sex=r.get('sex', ''), age=r.get('age', r.get('age_text', '')), role=role_of(r.get('role', '')) or r.get('role', ''), ship=re.sub(r'^HMS ', '', r.get('ship', '')), service=service, year=str(r.get('year', '')),
                   onset=r.get('onset', ''), onset_basis=r.get('onset_basis', ''), ill_until=r.get('ill_to', ''), diagnosis=r.get('dx', ''), group=r.get('group', ''), psychosis=int(r.get('psychosis') or 0), features=r.get('features', ''), cause=r.get('cause', ''),
                   treatment=r.get('treatment', ''), outcome=r.get('outcome', ''), followup=r.get('followup', ''), detail=r.get('detail') or 'C', summary=r.get('summary', ''), lat=r.get('lat', ''), lon=r.get('lon', ''),
                   people=r.get('n') or 1, sources=source, url=url, place=r.get('place', ''), coded_by=r.get('coded_by') or 'read')
        if len(got['onset']) == 10: got['year'] = got['onset'][:4]
        if got['age'] is None: got['age'] = ''
        if not re.match(r'^[\d.]*$', str(got['age'])): got['features'] = ';'.join(x for x in (got['features'], str(got['age'])) if x); got['age'] = ''
        for k in ('restraint', 'self_harm'):
            if r.get(k): got[k] = 1
        if r.get('family'): got['family_history'] = 1
        if r.get('doubted'): got['doubted'] = 1
        if r.get('prior'): got['earlier_episode'] = 1
        if r.get('group') == 'feigned or doubted': got['doubted'] = 1
        got['key'] = r.get('key') or f"{r.get('ship', '')}|{r.get('name', '')}"; got['extra_role'] = r.get('role', ''); got['cluster'] = r.get('cluster', ''); got['prior_text'] = r.get('prior', '') if isinstance(r.get('prior'), str) else ''
        rows.append(row(**got))
    FC = 'https://femaleconvicts.org.au/convict-ships/convict-ship-records'
    for r in module(CODING / 'rows_typed_journals.py').ROWS + module(CODING / 'rows_typed_second.py').ROWS: add(r, 'female convict ship', f"typed journal {r['pdf']} p.{r['page']}", r.get('url', FC))
    for r in module(CODING / 'rows_whaling.py').ROWS: add(r, 'whaler', 'whaling log ' + r.get('source_ref', ''), r.get('url', ''))
    for r in module(CODING / 'rows_navy_logs.py').ROWS: add(r, 'naval ship', "ship's log, naval-history.net", r.get('url', ''))
    for r in module(CODING / 'rows_cliwoc.py').ROWS: add(r, {'warship': 'naval ship'}.get(r.get('ship_type', ''), r.get('ship_type', '')), r.get('source_ref', ''), r.get('url', ''))
    for r in module(CODING / 'rows_books.py').ROWS: add(r, r['ship_type'], 'book: ' + r['source_ref'], r['url'])
    for r in module(CODING / 'rows_expeditions.py').ROWS: add(r, 'expedition', 'second-hand: ' + r['source_ref'], r['url'])
    for r in module(CODING / 'rows_literature.py').ROWS: add(r, {'warship': 'naval ship'}.get(r.get('ship_type', ''), r.get('ship_type', 'emigrant ship')), ('LEAD, unchecked: ' if r.get('lead') else 'second-hand: ') + str(r.get('source_ref', '')), r.get('url', ''))
    for l in tsv(CODING / 'letters.tsv'):
        y = re.search(r'\d{4}', l['date']).group(); collective = 'C' in l['flags']; r = l['role']
        rows.append(row(key=l['key'], name=l['name'], sex=l['sex'], age=l['age'], role=role_of(r) if role_of(r) else r, extra_role=r, ship=l['ship'], service='shore' if r in ('dockyard', 'civilian', 'detained civilian', 'volunteer') or re.search(r'Fencibles|Rendezvous|Signal|Impress|press gang|garrison', l['ship']) else 'naval ship',
                        year=y, onset=letter_day(l['date']), onset_basis='date of the letter', diagnosis=l['diagnosis'], group=l['group'], psychosis=int(l['psychosis']), features=l['features'], cause=l['cause'], outcome=l['outcome'].strip('-'),
                        summary=l['summary'], detail='C', people='several' if collective else 1, sources=l['ref'], url=l['url'], **flags(l['flags'].replace('C', ''))))
    added = [(p.name, r) for p in sorted(CODING.glob('added_*.tsv')) for r in tsv(p)]
    times = Counter()
    for _, r in added:
        add(r, r['service'], r['source'], r['url'])
        if r.get('key'): times[r['key']] += 1; rows[-1]['entry'] = r['key'] + (f" #{times[r['key']]}" if times[r['key']] > 1 else '')      # so that correcting a name or a date does not change the case number
    seen = {}
    for m in tsv(CODING / 'marines.tsv'):
        k = (surname(m['name']), m['joined'], m['discharged'])
        if k in seen: seen[k]['sources'] += '; ' + m['ref']; seen[k]['n_entries'] += 1; continue
        served = f"{int(m['discharged']) - int(m['joined'])} years' service" if m['joined'] and m['discharged'] else ''
        rows.append(row(name=m['name'], sex='M', age=m['age'], role='marine', service='marine service record', year=m['discharged'], onset_basis='year of discharge', diagnosis=m['reason'], group=m['group'], psychosis=int(m['psychosis']),
                        outcome='discharged', summary=m['summary'], cause='', features=served, detail='C', sources=m['ref'], url=m['url'], coded_by='rule', key=m['ref'])); seen[k] = rows[-1]
    if (CODING / 'families.tsv').exists():
        for l in tsv(CODING / 'families.tsv'):
            rows.append(row(name=l['name'], sex=l['sex'], role=l['role'], service='naval ship' if l['role'] == 'crew' else 'marine service record', year=l['year'], onset_basis='year given in a child\'s school application', diagnosis=l['diagnosis'], group=l['group'],
                            psychosis=int(l['psychosis']), outcome=l['outcome'], summary=l['summary'], detail='C', sources=l['ref'], url=l['url'], family_history=''))
    # ------------------------------------------------------------------ merge entries about the same person
    pin = {}                                                     # links made by hand
    if (CODING / 'same_person.tsv').exists():
        for l in tsv(CODING / 'same_person.tsv'):
            for s in l['entries'].split(' + '): pin[s.strip()] = l['person']
    parent = list(range(len(rows)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    by_journal = defaultdict(list); by_ship = defaultdict(list); pins = defaultdict(list)
    for i, r in enumerate(rows):
        if i < n_cat: by_journal[r['journal']].append(i)
        by_ship[re.sub(r'[^a-z]', '', r['ship'].lower())[:9]].append(i)
        if r['key'] in pin: pins[pin[r['key']]].append(i)
    for g in by_journal.values():
        for a in range(len(g)):
            for b in range(a):
                if same(rows[g[a]], rows[g[b]]) and not (CLINICAL.get(rows[g[a]]['group'], 9) == 14) != (CLINICAL.get(rows[g[b]]['group'], 9) == 14): parent[find(g[a])] = find(g[b])
    for k, g in by_ship.items():
        if not k: continue
        for i in g:
            if i < n_cat: continue
            for j in g:
                if j >= i or rows[i]['service'] in ('marine service record',): continue
                try: near = abs(int(rows[i]['year'][:4]) - int(rows[j]['year'][:4])) <= 1
                except ValueError: near = False
                a, b = dict(rows[i]), dict(rows[j])
                if near and (same(a, b) or same(dict(a, age=''), dict(b, age='')) and surname(a['name'])[0] and surname(a['name'])[1] == surname(b['name'])[1]): parent[find(i)] = find(j)
    for g in pins.values():
        for i in g[1:]: parent[find(i)] = find(g[0])
    groups = defaultdict(list)
    for i in range(len(rows)): groups[find(i)].append(rows[i])
    cases = []
    for g in groups.values(): c = merge(g); c['from'] = [r.get('entry') or f"{r['sources']}|{r['name']}|{r['onset'] or r['year']}" for r in g]; cases.append(c)
    # ------------------------------------------------------------------ voyage details
    for c in cases:
        v = voyages.get(c['journal'], {}); c['voyage'] = ''
        if not v and c['service'] == 'female convict ship':
            v = next((x for x in voyages.values() if x['ship'][:8].lower() == c['ship'][:8].lower() and x['year'] and c['year'] and abs(int(x['year']) - int(c['year'][:4])) <= 1), {})
        if v:
            c['voyage'] = v['ref']; s, o = day(v['departed']), day(c['onset'])
            if s and o and 0 <= (o - s).days <= 330: c['day_of_voyage'] = (o - s).days
        a, b = day(c['onset']), day(c['ill_until'])
        if c.get('spells'): c['days_ill'] = ''
        elif a and b and 0 <= (b - a).days <= 400: c['days_ill'] = (b - a).days
        elif b and a and (b - a).days < 0: c['ill_until'] = ''
    for c in cases:
        if not c['ship'] and c['service'] == 'naval ship': c['service'] = 'navy, ship not named'
        try: grown = float(c['age'] or 20) >= 12
        except ValueError: grown = True
        if not c['role'] and c['sex'] == 'F' and grown and 'convict' in c['service'] and not c['name'].startswith('Mrs'): c['role'] = 'convict (assumed)'
    # ------------------------------------------------------------------ what happened to them afterwards
    fu = tsv(CODING / 'followup.tsv')
    for l in fu:
        hit = [c for c in cases if c['ship'].lower().startswith(l['ship'].lower()[:7]) and same(dict(name=l['name'], age='', onset=''), dict(c, age='')) and c['year'] and abs(int(c['year'][:4]) - int(l['year'])) <= 2]
        l['case'] = hit[0] if hit else None
        if hit: hit[0]['followup'] = l['followup']
        else: print('no case found for follow-up:', l['name'], l['ship'])
    for c in cases:
        if c['group'] in ('', '-'): c['group'] = 'unclear'
    for c in cases: c['outcome'] = SAME_OUTCOME.get(c['outcome'], c['outcome']); c['role'] = plain_role(c['role'], c['service'])
    for c in cases:                                               # people nobody named go in square brackets
        n = c['name']
        if n and not n.startswith('[') and (re.match(r"(?:[a-z]|\d|The Revd$)", n) and not re.match(r'(?:de|van|von|private) ', n)): c['name'] = f'[{n}]'
        elif n.startswith('private '): c['name'] = 'P' + n[1:]
    cases.sort(key=lambda c: (c['year'][:4] or '9999', c['onset'] or '9', c['ship'], c['name']))
    number_cases(cases)
    with (DATA / 'cases.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, COLS, extrasaction='ignore'); w.writeheader(); w.writerows(cases)
    # ------------------------------------------------------------------ cases per voyage, so that every voyage has a numerator and a denominator
    per = Counter(c['voyage'] for c in cases if c['voyage']); mad = Counter(c['voyage'] for c in cases if c['voyage'] and int(c['psychosis']) >= 2)
    for v in voyages.values(): v['cases'] = per[v['ref']]; v['psychosis_2_or_3'] = mad[v['ref']]
    cols = [k for k in next(iter(voyages.values())) if k != 'url'] + ['url']
    with (DATA / 'voyages.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(voyages.values())
    with (DATA / 'followup.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['case_id', 'name', 'ship', 'year', 'diagnosis', 'psychosis', 'status', 'followup', 'source', 'url'])
        for l in sorted((l for l in fu if l['case']), key=lambda l: l['year']): c = l['case']; w.writerow([c['case_id'], c['name'], c['ship'], c['year'], c['diagnosis'], c['psychosis'], l['status'], l['followup'], l['source'], l['url']])
        known = {id(l['case']) for l in fu if l['case']}
        for c in cases:                                          # follow-ups that came with the source itself
            if c['followup'] and id(c) not in known: w.writerow([c['case_id'], c['name'], c['ship'], c['year'], c['diagnosis'], c['psychosis'], 'never recovered' if re.search('until he died|[Nn]ever recovered', c['followup']) else c['outcome'], c['followup'], c['sources'], c['url']])
    cl = module(CODING / 'clusters.py').CLUSTERS
    with (DATA / 'clusters.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(cl[0])); w.writeheader(); w.writerows(cl)
    read = {c['entry'] for c in codes.values()} | {k for _, r in added for k in (r.get('key') or '').split(' + ')} | {l['ref'] for l in tsv(CODING / 'letters.tsv')} | {m['ref'] for m in tsv(CODING / 'marines.tsv')}
    if (CODING / 'read_and_set_aside.txt').exists(): read |= set((CODING / 'read_and_set_aside.txt').read_text(encoding='utf-8').split('\n'))
    (CODING / 'read_already.txt').write_text('\n'.join(sorted(x for x in read if x)) + '\n', encoding='utf-8')
    report(cases, len(rows))
    return cases

def number_cases(cases):
    """a case keeps the number it was first given; new cases take the next free ones; a number is never used twice"""
    p = CODING / 'case_ids.tsv'; old = {l['entry']: int(l['case_id'][2:]) for l in tsv(p)} if p.exists() else {}; top = max(old.values(), default=0); taken = set()
    for c in cases:
        mine = sorted({old[k] for k in c['from'] if k in old} - taken)
        if mine: c['case_id'] = f'AP{mine[0]:04d}'; taken.add(mine[0])
        else: c['case_id'] = ''
    for c in cases:
        if not c['case_id']: top += 1; c['case_id'] = f'AP{top:04d}'
        for k in c['from']: old[k] = int(c['case_id'][2:])
    p.write_text('case_id\tentry\n' + ''.join(f'AP{v:04d}\t{k}\n' for k, v in sorted(old.items(), key=lambda x: (x[1], x[0]))), encoding='utf-8')

def letter_day(s):
    m = re.search(r'(\d{4})\s+([A-Z][a-z]{2,8})\.?\s+(\d{1,2})', s) or None
    if m: y, mo, d = m.groups()
    else:
        m = re.search(r'(\d{1,2})\s+([A-Z][a-z]{2,8})\.?\s+(\d{4})', s)
        if not m: return ''
        d, mo, y = m.groups()
    k = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
    try: return date(int(y), k.index(mo[:3].lower()) + 1, int(d)).isoformat()
    except ValueError: return ''

SAME_OUTCOME = {'sent to hospital': 'landed to hospital', 'landed to asylum': 'asylum', 'sent to Bedlam': 'asylum', 'Bethlem': 'asylum', 'died in asylum care': 'died', 'went home': 'sent home', 'sent to his mother': 'sent home',
                'sent home under arrest': 'sent home', 'put ashore': 'sent ashore', 'set ashore': 'sent ashore', 'landed': 'sent ashore', 'moved ashore': 'sent ashore', 'landed at Tahiti': 'sent ashore', 'left at Bermuda': 'sent ashore',
                'almost recovered': 'improved', 'returned to duty': 'recovered', 'returned to ship': 'recovered', 'relieved of command': 'replaced', 'asked to be replaced': 'replaced', 'marked as a deserter': 'deserted'}
PLAIN_ROLES = {'crew', 'officer', 'soldier', 'marine', 'guard', 'convict', 'convict (assumed)', 'child', 'passenger', 'emigrant', 'enslaved', 'company official', 'clergyman', 'civilian', 'dock worker', 'impressed man', 'family of the guard', 'stowaway', 'prisoner', 'expedition member', 'airman', 'naval pensioner', 'labourer', 'other', ''}
SAME_ROLE = {'slave': 'enslaved', 'enslaved african': 'enslaved', 'enslaved africans': 'enslaved', 'assisted immigrant': 'emigrant', 'dockyard worker': 'dock worker', 'dockyard': 'dock worker', 'ballast heaver': 'dock worker', 'coal heaver': 'dock worker', 'dock hand': 'dock worker', 'porter': 'dock worker', 'foreman': 'dock worker',
             'pressed waterman': 'impressed man', 'trooper': 'soldier', 'farrier': 'soldier', 'royal naval pensioner': 'naval pensioner', 'royal navy pensioner': 'naval pensioner', "ship's doctor": 'officer', 'chief factor of the fort': 'company official', 'suspected deserter': 'prisoner', 'prisoner of war': 'prisoner', 'detained civilian': 'prisoner',
             'pilot': 'crew', 'logkeeper': 'crew', 'leader of the mutiny': 'crew', 'apprentice': 'crew', 'wireless operator': 'crew', 'anthropologist': 'expedition member', 'landscape artist': 'expedition member', 'interpreter and dog driver': 'expedition member', 'greenlandic hunter': 'expedition member', "the writer's companion on the expedition": 'expedition member'}
def plain_role(r, service):
    k = r.strip().lower()
    if k in PLAIN_ROLES: return k
    if k in SAME_ROLE: return SAME_ROLE[k]
    if k == 'volunteer': return 'crew' if 'ship' in service else 'civilian'
    if re.search(r'air ?mechanic|airman|air service', k): return 'airman'
    return 'crew' if service == "seamen's hospital" and k not in ('other', 'female', 'miner') else 'other'      # stokers, trimmers, fishermen and the rest
ORDER = {'died': 0, 'asylum': 1, 'invalided': 2, 'landed to hospital': 3, 'sent home': 4}
def merge(g):
    if len(g) == 1: return g[0]
    human = [r for r in g if r['coded_by'] != 'machine']
    if human and len(human) < len(g):                             # a machine draft about somebody already in the table adds its source and changes nothing else
        c = dict(merge(human)); c['n_entries'] = sum(r['n_entries'] for r in g); c['sources'] = '; '.join(dict.fromkeys(x for r in [c] + [r for r in g if r['coded_by'] == 'machine'] for x in r['sources'].split('; ') if x)); return c
    typed = [r for r in g if r['sources'].startswith('typed')]
    g = sorted(g, key=lambda r: (r['service'] == 'marine service record', not r['sources'].startswith('typed'), -int(r['psychosis']), CLINICAL.get(r['group'], 16), r['coded_by'] != 'read', -len(r['summary'])))
    c = dict(g[0])
    def join(k):
        out = []
        for r in g:
            for x in str(r[k] or '').split(';'):
                x = x.strip()
                if x and x.lower() not in [o.lower() for o in out]: out.append(x)
        return ';'.join(out)
    for k in ('features', 'cause', 'treatment'): c[k] = join(k)
    for k in ('restraint', 'self_harm', 'family_history', 'earlier_episode', 'doubted'): c[k] = 1 if any(r[k] for r in g) else ''
    c['psychosis'] = max(int(r['psychosis']) for r in g)
    if not typed: c['summary'] = max((r['summary'] for r in g if int(r['psychosis']) == c['psychosis']), key=len) or max((r['summary'] for r in g), key=len)
    elif not c['summary']: c['summary'] = max((r['summary'] for r in g), key=len)
    for k in ('age', 'sex', 'role', 'place', 'lat', 'lon', 'followup', 'journal', 'service', 'ship', 'diagnosis'):
        if not c[k]: c[k] = next((r[k] for r in g if r[k]), '')
    if not c['journal']: c['journal'] = next((r['journal'] for r in g if r['journal']), '')
    on = sorted(r['onset'] for r in g if len(r['onset']) == 10); off = sorted(r['ill_until'] for r in g if len(r['ill_until']) == 10)
    if on: c['onset'] = on[0]; c['onset_basis'] = next(r['onset_basis'] for r in g if r['onset'] == on[0])
    if off: c['ill_until'] = off[-1]
    end = None                                                    # separate spells: a fresh start more than two weeks after the last date on record
    for r in sorted((r for r in g if len(r['onset']) == 10), key=lambda r: r['onset']):
        if end and (day(r['onset']) - end).days > 14: c['spells'] = 2
        end = max(x for x in (end, day(r['onset']), day(r['ill_until'])) if x)
    outs = [r['outcome'] for r in g if r['outcome']]
    if outs: c['outcome'] = c['outcome'] if c['coded_by'] == 'read' and c['outcome'] and not ('died' in outs) else min(outs, key=lambda o: ORDER.get(o, 9))
    c['detail'] = min(r['detail'] or 'C' for r in g); c['coded_by'] = next(k for k in ('checked', 'read', 'rule', 'machine') if any(r['coded_by'] == k for r in g))
    c['n_entries'] = sum(r['n_entries'] for r in g); src = []
    for r in g:
        for s in r['sources'].split('; '):
            if s and s not in src: src.append(s)
    c['sources'] = '; '.join(src); c['year'] = min((r['year'] for r in g if r['year']), default='')
    return c

def report(cases, n):
    print(f'{n} source rows -> {len(cases)} cases'); print('by group:'); g = Counter(c['group'] or '-' for c in cases)
    for k, v in g.most_common(): print(f"   {v:5d}  {k:38s} psychosis 2 or 3: {sum(1 for c in cases if (c['group'] or '-') == k and int(c['psychosis']) >= 2)}")
    print('psychosis score:', dict(sorted(Counter(int(c['psychosis']) for c in cases).items()))); print('by service:', dict(Counter(c['service'] for c in cases).most_common()))

if __name__ == '__main__': main()

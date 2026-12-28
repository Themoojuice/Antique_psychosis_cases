#!/usr/bin/env python3
"""
DRAFT ROWS FOR THE TABLE
========================
Takes every passage in found/new_finds.csv that nobody has read, has an open language model read it, and adds a row to the master table for each one that looks like a case.

These rows are marked coded_by = machine. Nobody has checked them. Open the link, read the original, correct the row in coding/added_by_machine.tsv, and change "machine" to "checked".

In Google Colab (Runtime > Change runtime type > L4 GPU), after ships_log_scraper.py or read_handwriting.py:
    !python draft_rows.py

What it writes
    coding/added_by_machine.tsv     the new rows, which build_table.py merges into data/cases.csv
    coding/machine_said_no.tsv      passages it thought were not cases, with links, so that they can be looked at and are not drafted twice

How good is it? Tried on passages that had already been read by hand:
    English sick-list entries (100 that it had never seen): it finds 96% of the people scored 2 or 3, and is right 83% of the time when it says 2 or 3.
    Dutch company papers, eighteenth-century spelling (1,243 passages): it finds 86%, and is right 69% of the time.
So expect about one row in five to be wrong in English and nearly one in three in Dutch. Its usual mistake is to take "he raged like a madman" at its word.
"""
import csv, json, os, re, subprocess, sys, time
from pathlib import Path
from read_handwriting import finish, gather, tools

HERE = Path(__file__).resolve().parent; FOUND, CODING = HERE / 'found', HERE / 'coding'; OUT, NO = CODING / 'added_by_machine.tsv', CODING / 'machine_said_no.tsv'
MODEL = 'google/gemma-4-12B-it-qat-w4a16-ct'
COLS = ['service', 'source', 'url', 'ship', 'year', 'name', 'sex', 'age', 'role', 'onset', 'onset_basis', 'ill_to', 'dx', 'group', 'psychosis', 'features', 'cause', 'treatment', 'restraint', 'self_harm', 'family', 'prior', 'doubted', 'outcome', 'followup', 'detail', 'n',
        'place', 'lat', 'lon', 'cluster', 'summary', 'coded_by', 'key']
GROUPS = ['psychosis or mania', 'melancholia', 'puerperal', 'nostalgia', 'alcohol', 'delirium', 'epilepsy or seizures', 'epilepsy with psychosis', 'hysteria or functional', 'feigned or doubted', 'intellectual disability or dementia', 'nervous debility', 'heat', 'other neurological', 'unclear']
ROLES = ['crew', 'officer', 'soldier', 'passenger', 'emigrant', 'convict', 'slave', 'labourer', 'other', 'unknown']
OUTCOMES = ['', 'recovered', 'improved', 'died', 'landed to hospital', 'asylum', 'sent home', 'sent ashore', 'discharged', 'invalided', 'unfit', 'replaced', 'in hospital', 'confined', 'released']
SERVICE = {'voc': 'Dutch East India Company', 'west': 'Dutch West India Company', 'diaries': 'emigrant ship', 'hospital': "seamen's hospital", 'catalogue': 'naval ship', 'navy': 'naval ship', 'typed': 'female convict ship', 'whaling': 'whaler', 'logbooks': 'whaler', 'books': 'merchant ship', 'nznews': 'merchant ship', 'volunteers': 'merchant ship'}
ABOUT = {'voc': 'papers of the Dutch East India Company, in old Dutch, read from handwriting by a machine', 'west': 'papers of the Dutch West India Company and its colonies, in old Dutch, read from handwriting by a machine', 'diaries': "emigrant's diary, whaling log or company letter, typed up by a library", 'hospital': "admission register of the Dreadnought Seamen's Hospital, London", 'catalogue': "Royal Navy surgeon's journal or Admiralty letter, summarised by the UK National Archives", 'navy': 'log of a British warship, 1914-22',
         'typed': "surgeon's journal of a female convict ship", 'whaling': 'log of an American whaling ship', 'logbooks': "ship's log or sea diary, read from handwriting by a machine, about one long word in five wrong", 'books': 'printed voyage book', 'nznews': 'New Zealand newspaper, read by a machine', 'volunteers': 'log, diary or letter typed up by volunteers'}
CAP = {'intellectual disability or dementia': 0, 'other neurological': 0, 'nervous debility': 0, 'heat': 1, 'epilepsy or seizures': 0, 'nostalgia': 0, 'hysteria or functional': 0, 'feigned or doubted': 1, 'delirium': 2}      # the codebook's own limits
METHOD = re.compile(r"overboard|over ?the side|jump|leap|drown|throat|hang(ed|ing)?\b|hung\b|razor|shot|poison|stab|knife|cut (him|her)|into the (sea|water)|laudanum|swallow|strangl|noose|rope|starv|\bfood\b|\b(eat|eating|drink)\b", re.I)       # the table never records how anyone harmed himself
MIND = re.compile(r"insan|\bmad|crazy|crazed|craz|derang|demen|del[ei]r|lunat|lunac|\blun|mind|senses|melanch|despon|hyster|epil|\bfits?\b|convuls|mania|rav(ing|ed)|horrors|tremens|idiot|imbecil|nostalg|homesick|witch|haunt|vision|voices|ghost|strange|queer|\bodd|wits|reason|frantic|distract|possess|\bhead\b|nerv", re.I)
ONLY_EVENTS = re.compile(r"\s*(in irons|over ?board|jump\w* over\w*|wild)\s*(;|$)", re.I)      # words that flag a page but say nothing about anybody's mind
RULES = '''You help a psychiatrist who collects cases of madness from old ships' records, 1600 to 1922. Read one passage and fill in one row of his table. The text was read from handwriting or old print by a machine, so the spelling is rough. Some passages are in old Dutch.

IS IT A CASE?
Yes, if the passage records a real person (or a group) with a disturbed mind or behaviour who was aboard a ship, had come off one, was waiting to be shipped home, or served a ship or a shipping company. This covers insanity, "not in his senses", delirium, melancholy or despondency, fits, hysteria, homesickness, delirium tremens, weak intellect, and shamming any of these.
No, if the word is used loosely ("raged like a madman", "mad with joy", "drunk and senseless"), or is about animals, weather, laws, a building, a book or a play, or nobody in particular. Refusing work, fighting, deserting, falling overboard or being put in irons is not a case by itself.

THE FIELDS
case: true or false.
name: as written in the passage, without rank.
role: crew (sailors, cooks, stewards, carpenters, coopers, stokers, ship's boys) / officer (captains, mates, surgeons, lieutenants, merchants and clerks of a company) / soldier (also marines and guards) / passenger / emigrant / convict / slave / labourer / other / unknown.
rank: his job or rank, in modern English.
ship: the ship he was on. place: where it happened. date: YYYY-MM-DD, or just the year. age: a number.
words_used: the words for his state of mind, copied exactly from the passage, eight words at most.
group: a number. 1 insanity or mania. 2 melancholy or despondency. 3 insanity after childbirth. 4 homesickness. 5 drink, delirium tremens. 6 delirium from fever or injury. 7 fits, epilepsy, convulsions. 8 epilepsy together with insanity. 9 hysteria. 10 shamming, or doubted at the time. 11 idiocy, weak intellect, dementia. 12 nervous debility. 13 sunstroke or heat. 14 paralysis or other brain disease. 15 unclear.
psychosis: how sure we can be that he was psychotic.
  3 = at least one mad idea, vision, voice, or wild, bizarre, mute or manic behaviour is described.
  2 = he is called insane, deranged, crazy, a lunatic or out of his senses, and nothing more is described. Also delirium with visions or a fear of being harmed.
  1 = only possible: doubted, or better explained by drink, thirst or low mood. Also ordinary delirium in a fever.
  0 = fits, hysteria, homesickness, low spirits, idiocy, shamming, paralysis, headache.
restraint: true if he was tied, ironed, locked up or guarded because of it.
self_harm: true if he harmed himself, tried to, spoke of it, or went overboard on purpose.
outcome: one of "", recovered, improved, died, landed to hospital, asylum, sent home, sent ashore, discharged, invalided, unfit, replaced, in hospital, confined, released.
summary: one or two short sentences in plain modern English, in your own words, with only what the passage says. Never say how anyone harmed himself.
sure: low, medium or high: how sure you are of this row.

Leave a field empty if the passage does not say. Never guess a name, a ship or a date.'''
SCHEMA = {'type': 'object', 'additionalProperties': False, 'properties': {'case': {'type': 'boolean'}, 'name': {'type': 'string', 'maxLength': 80}, 'role': {'type': 'string', 'enum': ROLES}, 'rank': {'type': 'string', 'maxLength': 50}, 'ship': {'type': 'string', 'maxLength': 60}, 'place': {'type': 'string', 'maxLength': 60},
          'date': {'type': 'string', 'maxLength': 20}, 'age': {'type': 'string', 'maxLength': 6}, 'words_used': {'type': 'string', 'maxLength': 80}, 'group': {'type': 'integer', 'minimum': 1, 'maximum': 15}, 'psychosis': {'type': 'integer', 'minimum': 0, 'maximum': 3}, 'restraint': {'type': 'boolean'}, 'self_harm': {'type': 'boolean'},
          'outcome': {'type': 'string', 'enum': OUTCOMES}, 'summary': {'type': 'string', 'maxLength': 420}, 'sure': {'type': 'string', 'enum': ['low', 'medium', 'high']}}}
SCHEMA['required'] = list(SCHEMA['properties'])

def read_tsv(p):
    if not p.exists(): return []
    with p.open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def add_tsv(p, cols, rows):
    new = not p.exists()
    with p.open('a', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_NONE, quotechar=None, lineterminator='\n')
        if new: w.writerow(cols)
        for r in rows: w.writerow([re.sub(r'\s+', ' ', str(r.get(c, ''))).strip() for c in cols])

def row(find, d):
    """turns the model's answer into a row for the table, inside the codebook's limits"""
    g = GROUPS[d['group'] - 1]; p = min(d['psychosis'], CAP.get(g, 3)); p = 1 if g == 'alcohol' and p == 2 else p
    said = d['date'].strip(); m = re.match(r'(1[5-9]\d\d)(-\d\d-\d\d)?$', said)
    given = sorted(int(y) for y in re.findall(r'1[5-9]\d\d', (find['date'] or '') + (' ' + find['ref'] if find['collection'] in ('logbooks', 'volunteers') else '')))      # one volume can hold several voyages, years apart
    if m and given and not given[0] - 3 <= int(m[1]) <= given[-1] + 3: m = None           # a date far from the document's own is more likely a misreading
    year = m[1] if m else str(given[0]) if given else ''
    s, words = d['summary'].strip(), d['words_used'].strip()
    if d['self_harm'] and METHOD.search(s): s = 'The passage describes self-harm. Read the original.'
    if d['self_harm'] and METHOD.search(words): words = (re.search(rf'\w*(?:{MIND.pattern})\w*', words, re.I) or [''])[0]
    if d['sure'] == 'low': s += ' (The machine was not sure of this one.)'
    ship = d['ship'].strip() or (find['ref'] if find['collection'] == 'hospital' else '')
    return dict(service=SERVICE.get(find['collection'], 'merchant ship'), source=f"{find['ref']}, {find['where']}".strip(', ') + ' (drafted by machine)', url=find['url'], ship=ship, year=year, name=d['name'].strip() or '[not named]', age=d['age'] if re.fullmatch(r'\d{1,2}', d['age'].strip()) else '',
                role=('' if d['role'] == 'unknown' else 'civilian' if d['role'] == 'other' else d['role']), onset=said if m and m[2] else '', onset_basis='date in the passage' if m else 'date of the document', dx=words and f'"{words}"', group=g, psychosis=p, restraint=1 if d['restraint'] else '',
                self_harm=1 if d['self_harm'] else '', doubted=1 if g == 'feigned or doubted' else '', outcome=d['outcome'], detail='B' if p == 3 else 'C', place=d['place'].strip(), lat=find.get('lat') or '', lon=find.get('lon') or '', summary=(d['rank'].strip().capitalize() + '. ' if d['rank'].strip() else '') + s, coded_by='machine', key=find['key'])

def main():
    if not list(FOUND.glob('flagged_*.csv')): sys.exit('Nothing to do yet: run ships_log_scraper.py or read_handwriting.py first.')
    finds = gather(quiet=os.environ.get('READING_TOOLS') == 'yes')
    if not finds: print('No new passages to draft. The table is up to date.'); return
    tools()                                                          # from here on it runs inside the reading model's own software folder
    from vllm import LLM, SamplingParams
    from vllm.sampling_params import StructuredOutputsParams
    print(f'{len(finds)} new passages. Loading the model (three or four minutes) ...', flush=True)
    import torch
    old_card = torch.cuda.get_device_capability()[0] < 8
    model = LLM(model=MODEL, max_model_len=3584, gpu_memory_utilization=0.90, max_num_seqs=8 if old_card else 32, limit_mm_per_prompt={'image': 0, 'audio': 0, 'video': 0}, **({'dtype': 'float16', 'enforce_eager': True} if old_card else {})); how = SamplingParams(temperature=0, max_tokens=520, structured_outputs=StructuredOutputsParams(json=SCHEMA)); yes = no = 0; t0 = time.time()
    for k in range(0, len(finds), 160):
        part = finds[k:k + 160]; rows, nays = [], []
        ask = [[{'role': 'user', 'content': f"{RULES}\n\nSOURCE: {ABOUT.get(f['collection'], 'ship record')}. {f['ref']}, {f['date']}\nFLAGGED WORD: {f['diagnosis']}\n\nPASSAGE:\n{f['text'][:3800]}\n\nFill in the row as JSON."}] for f in part]
        for f, o in zip(part, model.chat(ask, how, use_tqdm=False, chat_template_kwargs={'enable_thinking': False})):
            try: d = json.loads(o.outputs[0].text)
            except ValueError: nays.append(dict(key=f['key'], word=f['diagnosis'], why='the machine gave no usable answer', url=f['url'])); continue
            if d['case'] and not d['self_harm'] and not MIND.search(d['words_used']) and all(ONLY_EVENTS.match(w) for w in f['diagnosis'].split(';')): nays.append(dict(key=f['key'], word=f['diagnosis'], why="nothing about anybody's mind", url=f['url'])); continue
            r = row(f, d)
            if d['case'] and r['year'] > '1922': nays.append(dict(key=f['key'], word=f['diagnosis'], why='after 1922: too recent for a public table', url=f['url']))
            elif d['case']: rows.append(r)
            else: nays.append(dict(key=f['key'], word=f['diagnosis'], why='not a case, it thought', url=f['url']))
        add_tsv(OUT, COLS, rows); add_tsv(NO, ['key', 'word', 'why', 'url'], nays); yes += len(rows); no += len(nays)
        print(f'   {k + len(part)} of {len(finds)} read, {yes} new rows, {time.time() - t0:.0f} s', flush=True)
    print(f'\n{yes} new rows, all marked "machine" until somebody checks them. {no} passages set aside as not cases.\nPutting the table together again ...', flush=True); subprocess.run([sys.executable, str(HERE / 'build_table.py')], stdout=subprocess.DEVNULL, check=True)
    with (HERE / 'data' / 'cases.csv').open(encoding='utf-8', newline='') as f: t = list(csv.DictReader(f))
    print(f"data/cases.csv now has {len(t)} cases, {sum(1 for r in t if r['coded_by'] == 'machine')} of them drafted by machine and unchecked.", flush=True); finish()

if __name__ == '__main__': main()

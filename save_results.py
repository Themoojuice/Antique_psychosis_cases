#!/usr/bin/env python3
"""
KEEP WHAT A SESSION FOUND
=========================
Colab wipes its disk when a session ends. This sends the new rows back to the project on GitHub, so that the master table there grows with every run.

It needs a key, made once and kept in Colab's own key store (the key icon on the left, name it GITHUB_TOKEN):
    github.com > your picture > Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token
    Repository access: only this one.    Permissions > Repository permissions > Contents: Read and write.    Nothing else.
Without a key it packs the same files into new_rows.zip instead.

What goes to GitHub: the machine-drafted rows, the rebuilt table, and the lists of what has been read. Never the texts themselves.
If the project changed on GitHub in the meantime, this takes the newer version and adds the session's rows to it.
"""
import csv, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent; REPO = 'Themoojuice/Antique_psychosis_cases'
ROWS = ['coding/added_by_machine.tsv', 'coding/machine_said_no.tsv']; LISTS = ['data/logbooks.csv', 'data/catalogue_records.csv', 'data/volunteer_volumes.txt']; BUILT = ['data/cases.csv', 'data/voyages.csv', 'data/followup.csv', 'data/clusters.csv', 'coding/case_ids.tsv', 'coding/read_already.txt']

def git(*a, quiet=False):
    r = subprocess.run(['git', *a], cwd=HERE, capture_output=True, text=True); out = re.sub(r'x-access-token:[^@]+@', '', r.stdout + r.stderr)          # never print the key
    if r.returncode and not quiet: sys.exit('GitHub did not accept that:\n' + out[-900:])
    return r.returncode, out.strip()

def lines(p): return p.read_text(encoding='utf-8').split('\n') if p.exists() else []
def join_rows(mine, theirs):
    """Adds the rows that the project's copy does not have yet, and puts a row that you have checked in place of the machine's version of it."""
    a, b = lines(mine), lines(theirs)
    if not b or not b[0]: theirs.write_text('\n'.join(a), encoding='utf-8'); return
    cols = b[0].split('\t'); k = cols.index('key'); rows = {l.split('\t')[k]: l for l in b[1:] if l}
    for l in a[1:]:
        if not l: continue
        r = dict(zip(a[0].split('\t'), l.split('\t'))); old = rows.get(r['key'])
        if old is None or (r.get('coded_by') == 'checked' and dict(zip(cols, old.split('\t'))).get('coded_by') != 'checked'): rows[r['key']] = '\t'.join(r.get(c, '') for c in cols)
    theirs.write_text('\n'.join([b[0], *rows.values()]) + '\n', encoding='utf-8')
def drop_refused():
    """A row that you marked "not a case" comes out of the project's copy as well."""
    rows, no = (HERE / p for p in ROWS); a, b = lines(rows), lines(no)
    if not a or not a[0] or not b or not b[0]: return
    n, w, k = b[0].split('\t').index('key'), b[0].split('\t').index('why'), a[0].split('\t').index('key')
    refused = {l.split('\t')[n] for l in b[1:] if l and l.split('\t')[w].startswith('checked by hand')}
    rows.write_text('\n'.join([a[0]] + [l for l in a[1:] if l and not refused & set(l.split('\t')[k].split(' + '))]) + '\n', encoding='utf-8')
def join_list(mine, theirs):
    if mine.suffix == '.txt': theirs.write_text('\n'.join(sorted({x for x in lines(mine) + lines(theirs) if x}, key=int)) + '\n', encoding='utf-8'); return
    def read(p):
        with p.open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f))
    a, b = read(mine), read(theirs); by = {r['id']: r for r in b}
    for r in a:
        o = by.get(r['id'])
        if o is None: b.append(r); by[r['id']] = r
        else:
            for c, v in r.items():
                if v and not o.get(c): o[c] = v                    # a volume read in this session is marked off in the project's list
    with theirs.open('w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, list(b[0]), extrasaction='ignore', restval='', lineterminator='\n'); w.writeheader(); w.writerows(b)

def hold_back(folder):
    """If step 5 was skipped or stopped half-way, some flagged passages never became rows. Their volumes stay on the list, so that the next session reads them again."""
    from read_handwriting import gather
    keys = [r['key'] for r in gather(quiet=True)]; logs = {k.split(' ')[1] for k in keys if k.startswith('log ')}; volumes = {k.split(' ')[1] for k in keys if k.startswith('ftp ')}; refs = {k.split('#')[0] for k in keys if k.startswith('ADM ')}
    for name, bad in ((LISTS[0], logs), (LISTS[1], refs)):
        p = folder / name
        if not bad or not p.exists(): continue
        with p.open(encoding='utf-8', newline='') as f: rows = list(csv.DictReader(f))
        cols = list(rows[0]); rows = [r for r in rows if r.get('ref') not in bad] if name == LISTS[1] else [dict(r, read_on='', flagged='') if r['id'] in bad else r for r in rows]
        with p.open('w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    p = folder / LISTS[2]
    if volumes and p.exists(): p.write_text('\n'.join(x for x in lines(p) if x and x not in volumes) + '\n', encoding='utf-8')
    if keys: print(f'{len(keys)} flagged passages have not been turned into rows yet, so what they come from stays on the list and will be read again. To keep them, run step 5 and then this one.', flush=True)

def main():
    key = os.environ.get('GITHUB_TOKEN', '').strip(); mine = [p for p in ROWS + LISTS if (HERE / p).exists()]
    if not key:
        failed, changed = git('status', '--porcelain', '--', *mine, *BUILT, quiet=True)
        if not failed and not changed: print('Nothing new to save.'); return
        with tempfile.TemporaryDirectory() as t, zipfile.ZipFile(HERE / 'new_rows.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            for p in mine: (Path(t) / p).parent.mkdir(parents=True, exist_ok=True); shutil.copy(HERE / p, Path(t) / p)
            hold_back(Path(t))
            for p in mine: z.write(Path(t) / p, p)
            for p in BUILT: z.write(HERE / p, p) if (HERE / p).exists() else None
        print('Not saved to GitHub: there is no key called GITHUB_TOKEN yet (the notes above this step say how to make one).\nThe same files are in new_rows.zip. Download it from the folder icon on the left before you close this page, or the new rows are lost.'); return
    url = f'https://x-access-token:{key}@github.com/{REPO}.git'
    with tempfile.TemporaryDirectory() as t:
        for p in mine: (Path(t) / p).parent.mkdir(parents=True, exist_ok=True); shutil.copy(HERE / p, Path(t) / p)
        hold_back(Path(t))
        git('fetch', '-q', '--depth', '1', url, 'main'); git('reset', '-q', '--hard', 'FETCH_HEAD')
        for p in mine:
            if p in ROWS: join_rows(Path(t) / p, HERE / p)
            else: join_list(Path(t) / p, HERE / p)
    drop_refused()
    subprocess.run([sys.executable, str(HERE / 'build_table.py')], stdout=subprocess.DEVNULL, check=True)
    git('add', *[p for p in ROWS + LISTS + BUILT if (HERE / p).exists()]); same, _ = git('diff', '--cached', '--quiet', quiet=True)
    if not same: print('Nothing new to save.'); return
    with (HERE / 'data' / 'cases.csv').open(encoding='utf-8', newline='') as f: n = list(csv.DictReader(f))
    m = sum(1 for r in n if r['coded_by'] == 'machine')
    git('-c', 'user.name=Ships log scraper', '-c', 'user.email=scraper@users.noreply.github.com', '-c', 'commit.gpgsign=false', 'commit', '-qm', f'New rows from a Colab session: {len(n)} cases, {m} of them unchecked'); git('push', '-q', url, 'HEAD:main')
    print(f'Saved to github.com/{REPO}. The table there now has {len(n)} cases, {m} of them drafted by machine and unchecked.')

if __name__ == '__main__': main()

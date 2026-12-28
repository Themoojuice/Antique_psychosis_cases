"""
CHECK THE MACHINE'S ROWS
========================
Shows the rows that the model drafted and nobody has checked, one at a time, with a link to the original page and the passage it came from.
In the notebook:  from check_rows import start; start()

    Right            keeps the row and marks it "checked"
    Score 0 to 3     changes the psychosis score first, if the machine got it wrong
    Not a case       takes the row out of the table and remembers why
    Later            leaves it as it is

Every press is saved at once in coding/added_by_machine.tsv. Run the last step of the notebook to send your checks to GitHub.
"""
import csv, html, subprocess, sys
from draft_rows import COLS, FOUND, HERE, NO, OUT, add_tsv, read_tsv

def write(rows):
    OUT.unlink(missing_ok=True); add_tsv(OUT, COLS, rows)
def passages():
    csv.field_size_limit(10 ** 9); p = {}
    for f in FOUND.glob('flagged_*.csv'):
        with f.open(encoding='utf-8', newline='') as h: p.update({r['key']: r['text'] for r in csv.DictReader(h)})
    return p

def start(at_least=0):
    import ipywidgets as W
    from IPython.display import HTML, display
    rows = read_tsv(OUT); text = passages(); todo = sorted((r for r in rows if r['coded_by'] == 'machine' and int(r['psychosis'] or 0) >= at_least), key=lambda r: -int(r['psychosis'] or 0)); done = [0]
    if not todo: print('Nothing to check: every row the machine drafted has been looked at.'); return
    page, score, box = W.HTML(), W.ToggleButtons(options=['0', '1', '2', '3'], description='Score', style={'button_width': '44px'}), W.HTML()
    def show():
        if not todo: page.value = '<b>All done.</b> Run the next step to put the table together again and save it.'; score.disabled = True; return
        r = todo[0]; score.value = r['psychosis'] or '0'; e = html.escape; t = text.get(r['key'].split(' + ')[0], '')
        page.value = (f"<p><b>{e(r['name'])}</b>, {e(r['ship'] or 'ship not named')}, {e(r['onset'] or r['year'])} &nbsp; ({len(todo)} left)</p><p>{e(r['summary'])}</p><p><i>{e(r['dx'])}</i>. The machine called it: {e(r['group'])}, score {r['psychosis']}.</p>"
                      f"<p><a href=\"{e(r['url'])}\" target=\"_blank\" style=\"font-size:16px\">Open the original page</a></p>" + (f'<details open><summary>The passage as the machine read it</summary><p style="max-width:760px">{e(t[:2200])}</p></details>' if t else ''))
    def right(_):
        if todo: r = todo.pop(0); r['psychosis'] = score.value; r['coded_by'] = 'checked'; r['source'] = r['source'].replace(' (drafted by machine)', ' (drafted by machine, checked by hand)'); r['summary'] = r['summary'].replace(' (The machine was not sure of this one.)', ''); write(rows); done[0] += 1; show()
    def wrong(_):
        if todo: r = todo.pop(0); rows.remove(r); write(rows); add_tsv(NO, ['key', 'word', 'why', 'url'], [dict(key=k, word=r['dx'], why='checked by hand: not a case', url=r['url']) for k in r['key'].split(' + ')]); done[0] += 1; show()
    def later(_):
        if todo: todo.append(todo.pop(0)); show()
    b = [W.Button(description=d, button_style=s, layout=W.Layout(width='110px', height='40px')) for d, s in (('Right', 'success'), ('Not a case', 'danger'), ('Later', ''))]
    for x, f in zip(b, (right, wrong, later)): x.on_click(f)
    display(W.VBox([page, score, W.HBox(b)])); show()

def rebuild():
    subprocess.run([sys.executable, str(HERE / 'build_table.py')], stdout=subprocess.DEVNULL, check=True)

exec(open('/content/wb/lib.py').read())
F='fl[]=identifier&fl[]=title&fl[]=creator&fl[]=year&fl[]=date&fl[]=description&fl[]=collection&fl[]=imagecount&fl[]=subject'
def adv(q,rows=500):
    r,s=G('https://archive.org/advancedsearch.php?'+F+'&output=json',params={'q':q,'rows':rows,'page':1},timeout=90)
    if isinstance(r,Exception): return 0,[]
    try: d=r.json()['response']; return d['numFound'],d['docs']
    except Exception as e: return -1,[]
MAD='(insane OR insanity OR lunatic OR deranged OR derangement OR crazy OR madness OR "mental illness" OR "mentally ill" OR delirious OR delirium OR hallucinations OR maniac OR raving OR melancholy)'
Q={'logs+mad':f'mediatype:texts AND (title:(logbook OR "log book" OR journal OR diary) AND (whaling OR voyage OR ship OR bark OR sea)) AND description:{MAD}',
'manuscript ship surgeon':'mediatype:texts AND (title:(surgeon) AND title:(journal OR diary OR log)) AND (ship OR voyage OR naval OR navy)',
'manuscripts sea diaries':'mediatype:texts AND subject:(manuscript OR manuscripts OR handwritten) AND (title:(voyage OR ship OR sea OR logbook OR cruise))',
'medical log':'mediatype:texts AND title:("medical journal" OR "medical log" OR "sick list" OR "sick book") AND (ship OR naval OR navy OR voyage OR "U.S.S.")',
'asylum casebook':'mediatype:texts AND title:("case book" OR casebook OR "case books") AND (asylum OR hospital OR insane OR lunatic)',
}
for n,q in Q.items():
    c,d=adv(q); P('#####',n,c)
    for x in d[:140]:
        de=x.get('description') or ''; de=' '.join(de) if isinstance(de,list) else de; de=re.sub(r'<[^>]+>',' ',de)
        m=[re.sub(r'\s+',' ',de[max(0,k.start()-110):k.end()+110]) for k in re.finditer(r'insan|lunat|derang|craz|madness|mental|deliri|hallucin|maniac|raving|melanch',de,re.I)][:3]
        co=x.get('collection'); co=co if isinstance(co,str) else ','.join((co or [])[:3])
        P(' ',x['identifier'],'|',str(x.get('title'))[:130],'|',str(x.get('year') or x.get('date'))[:10],'|',x.get('imagecount'),'|',co[:60],'|',' // '.join(m))

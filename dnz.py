exec(open('/content/wb/lib.py').read())
import pathlib
H=pathlib.Path('/content/h'); H.mkdir(exist_ok=True)
Q=['"became insane" voyage','"became insane" ship','"went mad" voyage','"went mad" "on board"','"insane" "on the voyage"','"insane" "during the voyage"','"insane" "on the passage"','"insane passenger"','"insane sailor"','"insane seaman"','"insane captain"','"insane immigrant"','"lunatic on board"','"lunatic" "immigrant ship"','"mad sailor"','"mad captain"','"mad seaman"','"madman on board"','"madman at sea"','"maniac on board"','"captain" "became insane"','"captain went mad"','"captain" "out of his mind" ship','"mate" "became insane"','"crew" "went mad"','"religious mania" ship voyage','"delirium tremens" captain voyage ship','"raving mad" ship','"raving mad" voyage','"lost his reason" voyage','"lost his reason" ship','"lost her reason" voyage','"deranged" "on the voyage"','"temporary insanity" "on board" ship','"insanity" "surgeon-superintendent"','"insane" "surgeon superintendent"','"insane" immigrants ship asylum','"lunatic asylum" "from the ship"','"aberration of mind" ship','"unsound mind" "on the voyage"','"mania" "on the voyage"','"melancholia" voyage ship','"violent maniac" ship','"running amok" ship','"ran amuck" ship crew','"hallucinations" ship captain','"imagined" "the crew" poison captain insane','"irons" insane sailor','"landed" insane "marine asylum"','"stowaway" insane','"coolie ship" insane','"emigrant ship" insane','"puerperal mania" ship','"homesickness" insane voyage','"adrift" "went mad" boat','"shipwrecked" "went mad"','"open boat" "delirious"','"drinking salt water" mad','"whaler" insane','"antarctic" insane expedition']
def one(q):
    got=[]; tot=None
    for pg in range(1,7):
        for k in range(4):
            r,t=G('https://api.digitalnz.org/records.json',params={'text':q,'page':pg,'per_page':100,'and[primary_collection][]':'Papers Past','fields':'id,title,fulltext,date,landing_url,publisher'},timeout=90)
            if not isinstance(r,Exception) and r.status_code==200: break
            time.sleep(4*(k+1))
        else: print('fail',q,pg,tx(r,150),flush=True); break
        j=r.json()['search']; tot=j['result_count']; got+=j['results']
        if pg*100>=tot: break
        time.sleep(0.4)
    return q,tot,got
if __name__=='__main__':
    R={}; C={}
    with ThreadPoolExecutor(3) as ex:
        for q,tot,got in ex.map(one,Q):
            C[q]=tot; n0=len(R)
            for x in got: R.setdefault(x['id'],dict(x,q=q))
            print(tot,len(got),len(R)-n0,q,flush=True)
    json.dump(list(R.values()),open(H/'dnz.json','w'),ensure_ascii=False); print('DNZ',len(R),collections.Counter((str((x.get('date') or [''])[0])[:3]) for x in R.values()).most_common(20))

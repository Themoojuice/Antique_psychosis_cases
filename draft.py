# an open language model reads each flagged passage and drafts a row for the table; run on a machine with a graphics card
import json,re,os,time,sys,pathlib,collections
MODEL=os.environ.get('DM','google/gemma-4-12B-it-qat-w4a16-ct')
GROUPS=['psychosis or mania','melancholia','puerperal','nostalgia','alcohol','delirium','epilepsy or seizures','epilepsy with psychosis','hysteria or functional','feigned or doubted','intellectual disability or dementia','nervous debility','heat','other neurological','unclear']
ROLES=['crew','officer','soldier','passenger','emigrant','convict','slave','labourer','other','unknown']
OUTCOMES=['','recovered','improved','died','landed to hospital','asylum','sent home','sent ashore','discharged','invalided','unfit','replaced','in hospital','confined','released']
RULES='''You help a psychiatrist who collects cases of madness from old ships' records, 1600 to 1922. Read one passage and fill in one row of his table. The text was read from handwriting or old print by a machine, so the spelling is rough. Some passages are in old Dutch.

IS IT A CASE?
Yes, if the passage records a real person (or a group) with a disturbed mind or behaviour who was aboard a ship, had come off one, was waiting to be shipped home, or served a ship or a shipping company. This covers insanity, "not in his senses", delirium, melancholy or despondency, fits, hysteria, homesickness, delirium tremens, weak intellect, and shamming any of these.
No, if the word is used loosely ("raged like a madman", "mad with joy", "drunk and senseless"), or is about animals, weather, laws, a building, a book or a play, or nobody in particular.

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
SCHEMA={'type':'object','properties':{'case':{'type':'boolean'},'name':{'type':'string','maxLength':80},'role':{'type':'string','enum':ROLES},'rank':{'type':'string','maxLength':50},'ship':{'type':'string','maxLength':60},'place':{'type':'string','maxLength':60},'date':{'type':'string','maxLength':20},'age':{'type':'string','maxLength':6},'words_used':{'type':'string','maxLength':80},'group':{'type':'integer','minimum':1,'maximum':15},'psychosis':{'type':'integer','minimum':0,'maximum':3},'restraint':{'type':'boolean'},'self_harm':{'type':'boolean'},'outcome':{'type':'string','enum':OUTCOMES},'summary':{'type':'string','maxLength':420},'sure':{'type':'string','enum':['low','medium','high']}},
 'required':['case','name','role','rank','ship','place','date','age','words_used','group','psychosis','restraint','self_harm','outcome','summary','sure'],'additionalProperties':False}
def load(model=MODEL,maxlen=3584):
    from vllm import LLM
    return LLM(model=model,max_model_len=maxlen,gpu_memory_utilization=0.90,max_num_seqs=32,limit_mm_per_prompt={'image':0,'audio':0,'video':0})
def params():
    from vllm import SamplingParams
    try:
        from vllm.sampling_params import StructuredOutputsParams
        return SamplingParams(temperature=0,max_tokens=520,structured_outputs=StructuredOutputsParams(json=SCHEMA))
    except ImportError:
        from vllm.sampling_params import GuidedDecodingParams
        return SamplingParams(temperature=0,max_tokens=520,guided_decoding=GuidedDecodingParams(json=SCHEMA))
def draft(llm,items):
    """items: dicts with 'text' and optionally 'about' (where it comes from) and 'word' (what was flagged)"""
    ms=[[{'role':'user','content':RULES+'\n\nSOURCE: '+(x.get('about') or 'ship record')+'\nFLAGGED WORD: '+(x.get('word') or '')+'\n\nPASSAGE:\n'+x['text'][:3800]+'\n\nFill in the row as JSON.'}] for x in items]
    out=llm.chat(ms,params(),use_tqdm=False,chat_template_kwargs={'enable_thinking':False}); R=[]
    for o in out:
        try: r=json.loads(o.outputs[0].text); r['group']=GROUPS[r['group']-1]; R.append(r)
        except Exception: R.append({'case':None,'bad':o.outputs[0].text[:200]})
    return R
if __name__=='__main__':
    t=time.time(); llm=load(); print('LOADED',round(time.time()-t),'s',flush=True)
    for f in sys.argv[1:]:
        I=json.load(open(f)); o=pathlib.Path(f.replace('.json','')+'_drafts2.json'); t=time.time(); R=[]
        for k in range(0,len(I),160):
            R+=draft(llm,I[k:k+160]); o.write_text(json.dumps(R,ensure_ascii=False)); print(f,len(R),'of',len(I),round(time.time()-t),'s',flush=True)
    print('DRAFTDONE',flush=True)

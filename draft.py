# an open language model reads each flagged passage and drafts a row for the table; run on a machine with a graphics card
import json,re,os,time,sys,pathlib,collections
MODEL=os.environ.get('DM','google/gemma-4-31B-it-qat-w4a16-ct')
GROUPS=['psychosis or mania','melancholia','puerperal','nostalgia','alcohol','delirium','epilepsy or seizures','epilepsy with psychosis','hysteria or functional','feigned or doubted','intellectual disability or dementia','nervous debility','heat','other neurological','unclear']
RULES='''You help a psychiatrist who collects cases of madness from old ships' records (1600-1922). You read one passage and decide whether it records a case for his table. The text was read by a machine from handwriting or old print, so spelling is rough. Some passages are in old Dutch.

A CASE is a real person (or group) in the passage whose mind or behaviour was disturbed: insane, deranged, crazy, delirious, melancholic, having fits, drunk to the point of delirium tremens, "not in his senses", locked up as a lunatic, or shamming any of these. They must have been on a ship, come by ship, been sent by ship, or served a ship or a shipping company.
NOT a case: the word is used loosely ("acted like a madman", "mad with joy", "insane idea", "drunk and senseless" with nothing more), it is about animals, weather, laws, books or a play, it is a joke, or nobody in particular is meant.

Psychosis score: 3 = delusions, hallucinations, disorganised, catatonic or manic behaviour is described. 2 = called insane, deranged, crazy or a lunatic but not described. 1 = possible only: doubted at the time, or better explained by drink, fever, thirst, injury or low mood. 0 = fits, hysteria, homesickness, shamming, plain fever. Delirium from fever is 1, or 2 if visions or persecutory beliefs are described.

Write the summary in plain modern English, one or two short sentences, in your own words, only from what the passage says. Never say how anyone harmed or tried to harm himself: write "self-harm" only in the flag. If something is not stated leave it empty; never guess a name, ship or date.'''
SCHEMA={'type':'object','properties':{'case':{'type':'boolean'},'name':{'type':'string','maxLength':80},'role':{'type':'string','enum':['crew','officer','soldier','passenger','emigrant','convict','slave','labourer','other','unknown']},'rank':{'type':'string','maxLength':50},'ship':{'type':'string','maxLength':60},'place':{'type':'string','maxLength':60},'date':{'type':'string','maxLength':20},'age':{'type':'string','maxLength':6},'words_used':{'type':'string','maxLength':70},'group':{'type':'string','enum':GROUPS},'psychosis':{'type':'integer','minimum':0,'maximum':3},'restraint':{'type':'boolean'},'self_harm':{'type':'boolean'},'outcome':{'type':'string','maxLength':50},'summary':{'type':'string','maxLength':420},'sure':{'type':'string','enum':['low','medium','high']}},
 'required':['case','name','role','rank','ship','place','date','age','words_used','group','psychosis','restraint','self_harm','outcome','summary','sure'],'additionalProperties':False}
def load(model=MODEL,maxlen=3072):
    from vllm import LLM
    return LLM(model=model,max_model_len=maxlen,gpu_memory_utilization=0.94,trust_remote_code=True,max_num_seqs=16,limit_mm_per_prompt={'image':0,'audio':0,'video':0} if 'gemma-4' in model else {'image':0},enforce_eager=False)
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
    ms=[[{'role':'user','content':RULES+'\n\nSOURCE: '+(x.get('about') or 'ship record')+'\nFLAGGED WORD: '+(x.get('word') or '')+'\n\nPASSAGE:\n'+x['text'][:3800]+'\n\nAnswer in JSON.'}] for x in items]
    out=llm.chat(ms,params(),use_tqdm=False,chat_template_kwargs={'enable_thinking':False}); R=[]
    for o in out:
        try: R.append(json.loads(o.outputs[0].text))
        except Exception: R.append({'case':None,'bad':o.outputs[0].text[:200]})
    return R
if __name__=='__main__':
    t=time.time(); llm=load(); print('LOADED',round(time.time()-t),'s',flush=True)
    for f in sys.argv[1:]:
        I=json.load(open(f)); o=pathlib.Path(f.replace('.json','')+'_drafts.json'); t=time.time(); R=[]
        for k in range(0,len(I),160):
            R+=draft(llm,I[k:k+160]); o.write_text(json.dumps(R,ensure_ascii=False)); print(f,len(R),'of',len(I),round(time.time()-t),'s',flush=True)
    print('DRAFTDONE',flush=True)

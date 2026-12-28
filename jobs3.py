# second list: whole stretches for the other known cases
import json,pathlib
J=[]
def add(v,a,b): J.extend([v,n] for n in range(a,b))
add('atlasshipofnewyo00atla',196,245); add('adelinegibbsbark00adel_1',4,110); add('journalofadeline1875adel',176,186); add('andrewhicksbarko00andr_0',36,75); add('journalofandrewh00andr',36,80)
add('fenelonshipofnew00fene',4,140); add('fenelonshipofnew00fene',140,330); add('logbookofkathlee1871kath',200,260); add('palmettobarkofne00palm_0',4,200)
pathlib.Path('/content/jobs/007_cases2.json').write_text(json.dumps(J)); print('asked for',len(J))

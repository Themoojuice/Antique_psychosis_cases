import json,glob,os
N=json.load(open('/content/vol_pages.json'))
FULL=['unionbarkofnewbe00unio','KWM-762','williambayliesst00will_6','abbiebradfordsch00abbi_0','logbookofabigail1831abig','helenmarbarkofne00hele_2','lottiebeardschoo00lott','fenelonshipofnew00fene','KWM-542','ODHS-877','KWM-741']
DATED=[v for v in N if v not in FULL]
J=[]
for v in DATED: J+=[[v,k] for k in range(3,(N[v] or 200),12)]
json.dump(J,open('/content/jobs/010_probe.json','w'))
F=[]
for v in FULL: F+=[[v,k] for k in range(2,(N[v] or 260))]
json.dump(F,open('/content/jobs/020_full.json','w')); print('probe',len(J),'full',len(F))

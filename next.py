import subprocess,os,re,json
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
x=open('/content/lit/ambon2.txt',errors='replace').read().split('\f')
for p in (400,401,402): print('=== page',p,'\n',x[p-1][:5200])
UA='research script (github.com/Themoojuice/Antique_psychosis_cases)'
pid='urn:globalise:NL-HaNA_1.04.02_3915_0142'
for u in (f'https://transcriptions.globalise.huygens.knaw.nl/detail/{pid}',f'https://gloccoli.tt.di.huc.knaw.nl/projects/globalise/{pid}?includeResults=iiif,bodyId',f'https://broccoli.tt.di.huc.knaw.nl/projects/globalise/{pid}?includeResults=iiif',f'https://gloccoli.tt.di.huc.knaw.nl/projects/globalise/{pid}','https://transcriptions.globalise.huygens.knaw.nl/config.json','https://transcriptions.globalise.huygens.knaw.nl/'):
    r=sh(f'curl -sL -m 60 -A "{UA}" -w "\\n[%{{http_code}} %{{content_type}} %{{size_download}}]" "{u}"'); print('\n##',u,'\n',r[:900],'...',r[-60:])
    for m in list(dict.fromkeys(re.findall(r'https?://[^"\'\s<>\\]+(?:iiif|iip|archief)[^"\'\s<>\\]*',r)))[:12]: print('   ',m)
    for m in list(dict.fromkeys(re.findall(r'(?:src|href)="([^"]+\.js)"',r)))[:4]: print('   js',m)

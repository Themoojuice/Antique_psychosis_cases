import re,glob,collections
C=collections.Counter(f[14:].split('/')[0] for f in glob.glob('/content/read/*/*.txt'))
P1=re.compile(r"craz|insan|insain|derang|lunat|raving|deliri|mad ?man|madness|\b(is|was|been|gone|went|quite|stark|got) mad\b|out of his (head|mind|sen)|(right|sound) mind|beside himself|bewilder|melanchol|strange(ly)? (act|in|man)|act\w* (very )?(strange|queer|odd)|epilep|\bfits?\b(?! (of rain|for sea|for service|out|the|new|a new|up|on|in|to|and start))|convuls|straight jacket|strait",re.I)
def show(v,a=0,b=9999,w=170,p=P1,cap=60):
    n=0
    for d in sorted(glob.glob(f'/content/read/{v}')):
        for f in sorted(glob.glob(d+'/*.txt')):
            k=int(f[-8:-4])
            if not a<=k<b: continue
            x=re.sub(r'\s+',' ',open(f).read()); last=-999
            for m in p.finditer(x):
                if m.start()-last<w: continue
                last=m.start(); n+=1
                if n<=cap: print(f'{d[14:]} n{k}: ...'+x[max(0,m.start()-w):m.end()+w])
    print('--',v,n,'\n')
print({v:c for v,c in C.items() if c>150})
for v in ('fenelonshipofnew00fene','atlasshipofnewyo00atla','abbiebradfordsch00abbi_0','ODHS-877','KWM-741','logbookofkathlee1871kath','palmettobarkofne00palm_0','odhs-97','stellabarkofnewb00stel','stellabarkofnewb00stel_0','35final','mhm_maritimeheritagemn_31','KWM-378','lottiebeardschoo00lott'): show(v)

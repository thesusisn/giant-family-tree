"""Download every recorded ancestor of the three noble immigrants from WikiTree into work/deep_raw.json. Run again until it says COMPLETE."""
import json,urllib.request,urllib.parse,sys,time
from concurrent.futures import ThreadPoolExecutor as T
import os
F='Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameCurrent,Nicknames,Prefix,Suffix,Gender,BirthDate,DeathDate,BirthLocation,DeathLocation,Father,Mother,DataStatus'
D=json.load(open('work/deep_raw.json')) if os.path.exists('work/deep_raw.json') else {}
tried=set(json.load(open('work/deep_tried.json'))) if os.path.exists('work/deep_tried.json') else set()
def get(keys):
    q=urllib.parse.urlencode(dict(action='getPeople',keys=','.join(keys),ancestors=6,limit=1000,fields=F,appId='familytree')).encode()
    for t in range(3):
        try:return json.load(urllib.request.urlopen(urllib.request.Request('https://api.wikitree.com/api.php',q),timeout=20))[0].get('people') or {}
        except Exception as e:err=str(e);time.sleep(2+3*t)
    print('ERR',err);return None
if not D:
    seed=['Baillon-1','Couvent-6','Boileau-43'];D.update({k:v for k,v in get(seed).items() if int(k)>0})
if 'Craon-3' not in {v['Name'] for v in D.values()}:D.update({k:v for k,v in get(['Craon-3','De_Flandres-2']).items() if int(k)>0})
for S in("D'Artois-18",'Ponthieu-127','Capet-668','Capet-670'):
    if S not in {v['Name'] for v in D.values()}:
        r=get([S]);print(S,len(r or {}));D.update({k:v for k,v in (r or {}).items() if int(k)>0})
t0=time.time()
with T(5) as ex:
    while time.time()-t0<int((sys.argv+[60])[1]):
        need=sorted({str(v.get(f)) for v in D.values() for f in('Father','Mother') if v.get(f) and int(v[f])>0 and str(v[f]) not in D}-tried)
        if not need:print('COMPLETE');break
        need=need[:400];B=[need[i:i+80] for i in range(0,len(need),80)]
        for b,r in zip(B,ex.map(get,B)):
            if r is None:continue
            D.update({k:v for k,v in r.items() if int(k)>0});tried|=set(b)
        print(len(D),'need',len(need),flush=True)
json.dump(D,open('work/deep_raw.json','w'));json.dump(sorted(tried),open('work/deep_tried.json','w'))

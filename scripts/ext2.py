import json,sys
sys.path.insert(0,'scripts');import wt
wt.C='work/wt_b.json'
from wt import get
from concurrent.futures import ThreadPoolExecutor
A=json.load(open('work/anc.json'))
F2='Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameCurrent,Gender,BirthDate,DeathDate,BirthLocation,DeathLocation,DataStatus,Father,Mother,Privacy'
for r in range(3):
    fr=sorted({str(q) for v in A.values() for q in(v.get('Father'),v.get('Mother')) if q and int(q)>0 and str(q) not in A})
    print(r,len(A),len(fr))
    if not fr:break
    ch=[fr[i:i+20] for i in range(0,len(fr),20)]
    with ThreadPoolExecutor(2) as e:
        for j in e.map(lambda c:get(dict(action='getPeople',keys=','.join(c),fields=F2,ancestors=5,limit=1000)),ch):
            for v in ((j or [{}])[0].get('people') or {}).values():
                if v.get('Id'):A[str(v['Id'])]=v
json.dump(A,open('work/anc2.json','w'),ensure_ascii=False)
import collections
print(len(A),sorted(collections.Counter(int((v.get('BirthDate')or'0')[:2] or 0) for v in A.values()).items()))

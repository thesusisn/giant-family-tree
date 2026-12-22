import json,sys
sys.path.insert(0,'scripts')
import wt
from wt import get
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('work/data2.json'));P=d['p']
conf={i:p['wt'] for i,p in enumerate(P) if p.get('wt') and p['st']=='v'}
F2='Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameCurrent,Gender,BirthDate,DeathDate,BirthLocation,DeathLocation,DataStatus,Father,Mother,Privacy'
ks=sorted(set(conf.values()));ch=[ks[i:i+20] for i in range(0,len(ks),20)]
def f(c):return get(dict(action='getPeople',keys=','.join(c),fields=F2,ancestors=5,limit=1000))
A={}
with ThreadPoolExecutor(3) as e:
    for c,j in zip(ch,e.map(f,ch)):
        j=j[0];print(len(c),j.get('status'),len(j.get('people') or {}))
        for v in (j.get('people') or {}).values():
            if v.get('Id'):A[str(v['Id'])]=v
json.dump(A,open('work/anc.json','w'),ensure_ascii=False)
json.dump(wt.cache,open(wt.C,'w'))
N={v.get('Name','').replace(' ','_'):k for k,v in A.items()}
kids={}
for i,p in enumerate(P):kids.setdefault(p['c'],[]).append(i)
tot=0;dep={};open_=set()
def walk(i,g,seen):
    global tot
    v=A.get(str(i))
    if not v or i in seen:
        if not v:open_.add(i)
        return
    tot+=1;dep[g]=dep.get(g,0)+1
    for q in(v.get('Father'),v.get('Mother')):
        if q and int(q)>0:walk(q,g+1,seen|{i})
spots=0;miss=0
for i,w in conf.items():
    v=A.get(N.get(w.replace(' ','_')))
    if not v:miss+=1;continue
    have={P[k]['s'] for k in kids.get(i,[]) if P[k]['st']!='x'}
    for q,s in((v.get('Father'),'M'),(v.get('Mother'),'F')):
        if q and int(q)>0 and s not in have:spots+=1;walk(q,P[i]['g']+1,set())
print('missing',miss,'spots',spots,'new',tot,dict(sorted(dep.items())),'frontier',len(open_))

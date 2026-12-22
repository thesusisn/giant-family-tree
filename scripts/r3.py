import json,sys
sys.path.insert(0,'scripts')
import wt
from wt import get
from score import sim
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('work/data2.json'))['p'];C=json.load(open('work/r2.json'))
ks=sorted({m['Name'] for k in C.values() for s,m in k})
ch=[ks[i:i+25] for i in range(0,len(ks),25)]
FF='Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameCurrent,Gender,BirthDate,DeathDate,BirthLocation,Father,Mother'
f=lambda c:get(dict(action='getRelatives',keys=','.join(c),getParents=1,getChildren=1,getSpouses=1,fields=FF))
R={}
with ThreadPoolExecutor(4) as e:
    for j in e.map(f,ch):
        for it in (j or [{}])[0].get('items') or []:R[it['person']['Name'].replace(' ','_')]=it['person']
json.dump(wt.cache,open(wt.C,'w'))
kids={}
for i,p in enumerate(P):kids.setdefault(p['c'],[]).append(i)
y=lambda s:int((s or '0')[:4] or 0)
def rel(p,m):
    a=p['n'].split()
    fn=sim(' '.join(a[:2]),(m.get('FirstName')or'')+' '+(m.get('MiddleName')or''));ln=sim(' '.join(a[1:]),m.get('LastNameAtBirth')or'')
    if fn<.75 or ln<.75:return 0
    yb,yd=y(m.get('BirthDate')),y(m.get('DeathDate'));s=1
    for u,v in((yb,p['by']),(yd,p['dy'])):
        if u and v:s+=1 if abs(u-v)<=2 else 0 if abs(u-v)<=6 else -1
    return s
new={}
for i,k in C.items():
    i=int(i);p=P[i];best=None
    for s,m in k:
        q=R.get(m['Name'].replace(' ','_'))
        if not q:continue
        if q.get('Gender') and p['s'] and q['Gender'][0]!=p['s']:continue
        fn=sim(' '.join(p['n'].split()[:3]),(m.get('FirstName')or'')+' '+(m.get('MiddleName')or''))
        if fn<.75:continue
        g=lambda t:[x for x in (q.get(t) or {}).values() if isinstance(x,dict)] if isinstance(q.get(t),dict) else []
        hits=[]
        if p['c']>=0:hits+=[('child',max([rel(P[p['c']],x) for x in g('Children')] or [0]))]
        for t in kids.get(i,[]):hits+=[('parent',max([rel(P[t],x) for x in g('Parents')] or [0]))]
        for t in kids.get(p['c'],[]):
            if t!=i:hits+=[('spouse',max([rel(P[t],x) for x in g('Spouses')] or [0]))]
        n=[h for h in hits if h[1]>=2];w=[h for h in hits if h[1]==1]
        sc=len(n)*2+len(w)+s/2
        if (len(n)>=1 and s>=0 and (s>=1 or len(n)>=2)) and (not best or sc>best[0]):best=(sc,m['Name'],s,n,w,m)
    if best:
        new[i]=best;print(i,p['n'][:34],p['by'],p['dy'],'->',best[1],best[5]['BirthDate'],best[5]['DeathDate'],best[2],best[3],best[4])
print(len(new))
json.dump({i:b[1] for i,b in new.items()},open('work/new.json','w'))

import json,collections
A=json.load(open('work/anc3.json'));P=json.load(open('work/data3.json'))['p'];nn=lambda s:s.replace(' ','_')
N={nn(v.get('Name','')):k for k,v in A.items()}
par={};src={}
from collections import deque
Q=deque()
for i,p in enumerate(P):
    if p.get('wt') and p['st'] in('v','w'):
        k=N.get(nn(p['wt']))
        if k and k not in src:src[k]=i;Q.append(k)
while Q:
    k=Q.popleft()
    for q,f in((A[k].get('Father'),'Father'),(A[k].get('Mother'),'Mother')):
        q=str(q or 0)
        if q in A and q not in src and q not in par:par[q]=(k,f);Q.append(q)
def path(k):
    o=[]
    while k in par:
        c,f=par[k];o.append((k,(A[c].get('DataStatus')or{}).get(f) if isinstance(A[c].get('DataStatus'),dict) else None));k=c
    return o,src[k]
g=collections.Counter()
for k in par:
    o,i=path(k);g[i]+=1
for i,c in g.most_common(30):
    print(c,P[i]['n'],P[i]['by'],P[i]['wt'],P[i]['l'],'g',P[i]['g'])
for nm in('Capet','Normandie','England','Plantagenet'):
    for k,v in A.items():
        if v.get('LastNameAtBirth')==nm and k in par:
            o,i=path(k);print('\n',P[i]['n'],P[i]['wt']);[print('   ',A[q]['Name'],A[q].get('FirstName'),A[q].get('LastNameAtBirth'),(A[q].get('BirthDate')or'')[:4],(A[q].get('DeathDate')or'')[:4],s) for q,s in reversed(o)];break
i=[i for i,p in enumerate(P) if 'Baillon' in p['n']];print([(P[k]['n'],P[k]['by'],P[k]['wt']) for k in i])
for k in i:
    while k>=0:print(P[k]['g'],P[k]['n'],P[k]['by'],P[k]['dy'],P[k]['st'],P[k].get('wt'));k=P[k]['c']

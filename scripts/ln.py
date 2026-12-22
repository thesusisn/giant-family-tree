import json,sys
sys.path.insert(0,'scripts');import wt
wt.C='work/wt_b.json'
from wt import get
d=json.load(open('work/data3.json'));P=d['p']
def down(i):
    o=[]
    while i>=0:o.append(i);i=P[i]['c']
    return o
b=next(i for i,p in enumerate(P) if p.get('wt')=='Baillon-1')
# all descents incl. repeats
par={}
for i,p in enumerate(P):
    if p['c']>=0:par.setdefault(i,[]).append(p['c'])
    for c in p.get('also') or []:par.setdefault(i,[]).append(c)
res=[]
def w(i,path):
    if i==0:res.append(path);return
    for c in dict.fromkeys(par.get(i,[])):w(c,path+[c])
w(b,[b]);print('descents',len(res))
for r in res:print([ (P[i]['n'][:28],P[i]['by'],P[i]['st']) for i in r])
FF='Id,Name,FirstName,LastNameAtBirth,BirthDate,DeathDate,BirthLocation'
j=get(dict(action='getRelatives',keys='Lévesque-811,Bérubé-378',getChildren=1,getSpouses=1,fields=FF))
for it in j[0]['items']:print(it['person']['Name'],[(c['Name'],c.get('FirstName'),c['BirthDate'],c['DeathDate']) for c in (it['person'].get('Children')or{}).values()])
for i in (43,44,72,115,116,24,71):
    print(i,P[i]['n'],P[i]['b'],P[i]['d'],P[i]['st'],P[i]['sib'][:8])
def s(**q):
    j=get(dict(action='searchPerson',limit=15,fields=FF+',Father,Mother',**q));print(q,[(m.get('Name'),m.get('FirstName'),m.get('BirthDate'),m.get('DeathDate'),m.get('BirthLocation'),m.get('Father'),m.get('Mother')) for m in (j or[{}])[0].get('matches',[]) if m.get('Name')])
s(FirstName='Julie',LastName='Lévesque',BirthDate='1797',dateSpread=4)
s(FirstName='Bruno',LastName='Laplante',BirthDate='1825',dateSpread=8)
s(FirstName='Bruno',LastName='Madore',BirthDate='1825',dateSpread=8)
s(FirstName='Bruno',LastName='Labourliere',BirthDate='1825',dateSpread=8)
s(FirstName='Alma',LastName='Madore',BirthDate='1863',dateSpread=5)
s(FirstName='Antoine',LastName='Laplante',BirthDate='1772',dateSpread=8)
s(FirstName='Antoine',LastName='Labourliere',BirthDate='1772',dateSpread=8)
s(FirstName='Pierre',LastName='Lévesque',BirthDate='1758',dateSpread=2)
K=get(dict(action='getPeople',keys='Capet-668',fields=FF+',Father,Mother,DataStatus',ancestors=9,limit=1000))
pp=K[0]['people'];v=next(x for x in pp.values() if x['Name']=='Capet-668');ch=[]
while v:ch.append((v['Name'],v['FirstName'],v['LastNameAtBirth'],v['BirthDate'],v['DeathDate']));v=pp.get(str(v['Father']))
print(ch)

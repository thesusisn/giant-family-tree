import json,sys,time
sys.path.insert(0,'scripts')
import wt
from wt import get,names,F
from concurrent.futures import ThreadPoolExecutor
import unicodedata,difflib,re
d=json.load(open('work/data2.json'));P=d['p']
def nz(s):return re.sub('[^a-z ]','',unicodedata.normalize('NFD',(s or '').lower())).strip()
def sm(a,b):return difflib.SequenceMatcher(None,nz(a),nz(b)).ratio()
todo=[i for i,p in enumerate(P) if p['g']>2 and p['st']=='' and (p['by'] or p['dy']) and (p['by'] or 1800)<1920]
kids={}
for i,p in enumerate(P):kids.setdefault(p['c'],[]).append(i)
FX=F.replace('Father,Mother','Father,Mother,Gender')
def one(i):
    p=P[i];f,l=names(p);w=[f]+[x for x in p['n'].split()[1:3] if len(x)>2 and x not in l]
    out={}
    for ln in l:
        for fn in dict.fromkeys(w):
            q=dict(action='searchPerson',FirstName=fn,LastName=ln,dateSpread=8,limit=30,fields=FX)
            q['BirthDate' if p['by'] else 'DeathDate']=str(p['by'] or p['dy'])
            j=get(q)
            for m in (j or [{}])[0].get('matches',[]) or []:
                if isinstance(m,dict) and m.get('Name'):out[m['Name']]=m
    return i,list(out.values())
t0=time.time();C={}
with ThreadPoolExecutor(4) as e:
    for i,r in e.map(one,todo):
        p=P[i];k=[]
        for m in r:
            b=int((m.get('BirthDate')or'0')[:4]);dd=int((m.get('DeathDate')or'0')[:4])
            if b and p['by'] and abs(b-p['by'])>8:continue
            if dd and p['dy'] and abs(dd-p['dy'])>12:continue
            s=(2 if b and b==p['by'] else 1 if b and p['by'] and abs(b-p['by'])<=2 else 0)+(2 if dd and dd==p['dy'] else 1 if dd and p['dy'] and abs(dd-p['dy'])<=2 else 0)
            f,l=names(p)
            nm=max(sm(x,m.get('LastNameAtBirth')) for x in l)
            if nm>=.7:k.append((s,m))
        k.sort(key=lambda x:-x[0]);C[i]=k[:6]
json.dump(wt.cache,open(wt.C,'w'))
print(len(todo),'cands',sum(bool(k) for k in C.values()),round(time.time()-t0))
json.dump(C,open('work/r2.json','w'),ensure_ascii=False)

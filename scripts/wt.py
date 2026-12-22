import json,re,subprocess,unicodedata,difflib,os,time,sys
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('work/data.json'))['p'];C='work/wt.json';cache=json.load(open(C)) if os.path.exists(C) else {}
F='Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameOther,BirthDate,DeathDate,BirthLocation,DeathLocation,Father,Mother'
def get(q):
    k=json.dumps(q,sort_keys=True)
    if k in cache:return cache[k]
    for t in range(3):
        r=subprocess.run(['curl','-s','-m','20','-G','https://api.wikitree.com/api.php?'+urlencode({**q,'appId':'treecheck'})],capture_output=True,text=True).stdout
        try: j=json.loads(r);cache[k]=j;return j
        except Exception: time.sleep(1.5*(t+1))
    return None
STOP={'dit','dite','de','la','le','van','von','der','des','du','the','of','ii','iv','jr','lady','sir','dr','or','née','baronet','i','4th','aka'}
def names(p):
    s=re.sub(r'\([^)]*\)',' ',p['n']);m=re.split(r'\s+dite?\s+',s,flags=re.I);out=[]
    for part in ([m[0]]+m[1:]):
        t=[w.strip('.,-/;') for w in re.split(r'[\s/]+',part)];t=[w for w in t if len(w)>1 and w.lower() not in STOP]
        out.append(t)
    f=out[0][0] if out[0] else '';l=[o[-1] for o in out if o and o[-1]!=f]
    return f,list(dict.fromkeys(l))[:2]
def one(i):
    p=P[i];f,l=names(p);r=[]
    for ln in l:
        q=dict(action='searchPerson',FirstName=f,LastName=ln,BirthDate=str(p['by']),dateSpread=3,limit=25,fields=F) if p['by'] else dict(action='searchPerson',FirstName=f,LastName=ln,DeathDate=str(p['dy']),dateSpread=3,limit=25,fields=F)
        j=get(q)
        if j is None: r.append('ERR');continue
        r+=[m for m in j[0].get('matches',[]) if isinstance(m,dict) and m.get('Name')]
        if any(str(m.get('BirthDate',''))[:4]==str(p['by']) for m in r if isinstance(m,dict)): break
    return i,r
if __name__=='__main__':
    t0=time.time()
    todo=[i for i,p in enumerate(P) if p['g']>2 and (p['by'] or p['dy']) and (p['by'] or 1800)<1920]
    res={}
    with ThreadPoolExecutor(4) as ex:
        for i,r in ex.map(one,todo): res[i]=r
    json.dump(cache,open(C,'w'));json.dump(res,open('work/match_raw.json','w'))
    print(len(todo),'errors',sum('ERR' in r for r in res.values()),'any',sum(bool(r) for r in res.values()),round(time.time()-t0),'s')

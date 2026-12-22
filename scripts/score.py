import json,re,unicodedata,difflib,sys
sys.path.insert(0,'scripts')
P=json.load(open('work/data.json'))['p'];R=json.load(open('work/match_raw.json'))
n=lambda s:re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',s or '').encode('ascii','ignore').decode().lower())
MON=dict(zip('jan feb mar apr may jun jul aug sep oct nov dec'.split(),range(1,13)));MON.update(fev=2,avr=4,mai=5,aou=8)
def full(e):
    o=set()
    for d,_ in e:
        m=re.search(r'(\d{1,2})\w*[ ,]+([a-zéû]{3})\w*[ ,]+(\d{4})',n(d) and d.lower()) or None
        if m: a,b,c=m[1],m[2],m[3]
        else:
            m=re.search(r'([a-z]{3})\w*\.? +(\d{1,2})\w*,? +(\d{4})',d.lower())
            if not m: continue
            a,b,c=m[2],m[1],m[3]
        b=n(b)[:3]
        if b in MON:o.add(f'{c}-{MON[b]:02d}-{int(a):02d}')
    return o
def sim(a,b):
    A=n(a).split();B=n(b).split()
    return max([difflib.SequenceMatcher(None,x,y).ratio() for x in A for y in B if len(x)>2 and len(y)>2] or [0])
def score(p,m):
    s=0;fb,fd=full(p['b']),full(p['d']);yb,yd=int(str(m.get('BirthDate') or 0)[:4]),int(str(m.get('DeathDate') or 0)[:4])
    f=sim(p['n'].split()[0]+' '+(p['n'].split()+[''])[1],(m.get('FirstName') or m.get('RealName') or '')+' '+(m.get('MiddleName') or ''));l=sim(' '.join(p['n'].split()[1:]),(m.get('LastNameAtBirth') or '')+' '+(m.get('LastNameOther') or ''))
    if f<.75 or l<.75:return 0
    if p['by'] and yb: s+=2 if abs(yb-p['by'])<=1 else (0 if abs(yb-p['by'])<=5 else -3)
    if m.get('BirthDate') in fb:s+=3
    if p['dy'] and yd: s+=2 if abs(yd-p['dy'])<=1 else (0 if abs(yd-p['dy'])<=5 else -2)
    if m.get('DeathDate') in fd:s+=3
    return s+f/2+l/2
if __name__=='__main__':
    out={}
    for i,r in R.items():
        c=sorted(((score(P[int(i)],m),m) for m in r if isinstance(m,dict)),key=lambda t:-t[0])
        if c and c[0][0]>=4.5: out[i]=dict(s=round(c[0][0],1),**c[0][1])
    json.dump(out,open('work/match.json','w'));print('strong',len(out),'of',len(R))

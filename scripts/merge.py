import json,sys,re,collections
sys.path.insert(0,'scripts');import wt
wt.C='work/wt_b.json'
from wt import get
from score import sim
d=json.load(open('work/data2.json'));P=d['p'];A=json.load(open('work/anc2.json'));new={int(k):v for k,v in json.load(open('work/new.json')).items() if k!='529'};new[115]='Leveque-387'
SAME={154,181,226,272}
F2='Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameCurrent,Gender,BirthDate,DeathDate,BirthLocation,DeathLocation,DataStatus,Father,Mother,Privacy'
for i in range(0,1):
    j=get(dict(action='getPeople',keys=','.join(sorted(set(new.values()))),fields=F2,ancestors=6,limit=1000))
    for v in j[0]['people'].values():
        if v.get('Id'):A[str(v['Id'])]=v
for r in range(3):
    fr=sorted({str(q) for v in A.values() for q in(v.get('Father'),v.get('Mother')) if q and int(q)>0 and str(q) not in A and int((v.get('BirthDate')or'1600')[:4]or 0)>1530})
    if not fr:break
    for k in range(0,len(fr),40):
        j=get(dict(action='getPeople',keys=','.join(fr[k:k+40]),fields=F2,ancestors=4,limit=1000))
        for v in ((j or[{}])[0].get('people')or{}).values():
            if v.get('Id'):A[str(v['Id'])]=v
nn=lambda s:s.replace(' ','_')
N={nn(v.get('Name','')):k for k,v in A.items()}
y=lambda s:int((s or'0')[:4]or 0)
MO='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def dt(s):
    if not s or s[:4]=='0000':return ''
    a,b,c=s.split('-');return ' '.join(x for x in[str(int(c)) if int(c) else '',MO[int(b)-1] if int(b) else '',str(int(a))] if x)
for i,w in new.items():
    if P[i]['st']=='':P[i]['st']='v';P[i]['wt']=w
kids=collections.defaultdict(list)
for i,p in enumerate(P):kids[p['c']].append(i)
used={}
for i,p in enumerate(P):
    if p.get('wt') and p['st']=='v':used.setdefault(N.get(nn(p['wt'])),i)
rej=collections.Counter();differ=[];old=set();also=collections.defaultdict(list)
n0=len(P);Q=[i for i,p in enumerate(P) if p.get('wt') and p['st']=='v']
from collections import deque
Q=deque(Q)
def med(k,seen):
    if k in seen or k not in A:return
    seen.add(k)
    for q in(A[k].get('Father'),A[k].get('Mother')):
        if q and int(q)>0:med(str(q),seen)
while Q:
    i=Q.popleft();p=P[i];k=N.get(nn(p['wt']));v=A.get(k)
    if not v:rej['nofetch']+=1;continue
    ds=v.get('DataStatus') or {};ds=ds if isinstance(ds,dict) else {}
    for f,s in(('Father','M'),('Mother','F')):
        q=v.get(f)
        if not q or int(q)<=0:continue
        q=str(q);u=A.get(q)
        if not u:rej['missing']+=1;continue
        ex=[t for t in kids[i] if P[t]['s']==s and P[t]['st']!='x']
        if ex:
            t=ex[0]
            if i<n0 and i in new and P[t]['st']!='v':
                l=sim(' '.join(P[t]['n'].split()[1:]),u.get('LastNameAtBirth')or'');fn=sim(P[t]['n'],(u.get('FirstName')or''))
                if t not in SAME and min(l,fn)<.7:differ.append((i,p['n'],f,t,P[t]['n'],P[t]['by'],P[t]['dy'],u['Name'],u.get('FirstName'),u.get('BirthDate'),u.get('DeathDate')))
                else:P[t]['st']='v';P[t]['wt']=u['Name'];used.setdefault(q,t);Q.append(t);rej['newly confirmed by link']+=1
            continue
        st=str(ds.get(f) or '')
        if st in('5','10'):rej['uncertain link']+=1;continue
        b,e,cb=y(u.get('BirthDate')),y(u.get('DeathDate')),y(v.get('BirthDate'))or p['by']or 0
        if not b and not e:rej['no dates']+=1;continue
        if (b or e-40)<1500:
            rej['before 1500']+=1;med(q,old);continue
        if b and cb and not(14<=cb-b<=(52 if s=='F' else 75)):rej['impossible dates']+=1;continue
        if e and cb and e<cb-(1 if s=='M' else 0):rej['impossible dates']+=1;continue
        if e and b and e-b>100:rej['impossible dates']+=1;continue
        if q in used:also[used[q]].append(i);rej['repeat']+=1;continue
        nm=' '.join(x for x in[(u.get('FirstName')or''),(u.get('MiddleName')or''),(u.get('LastNameAtBirth')or'')] if x)
        if not u.get('FirstName') or nm.lower().startswith('unknown') or 'Unknown'==u.get('FirstName'):rej['unnamed']+=1;continue
        nm=nm.replace(' Unknown',' (surname unknown)')
        # same person already elsewhere in the export
        dup=[t for t in range(n0) if b and P[t]['by'] and abs(P[t]['by']-b)<=1 and (not e or not P[t]['dy'] or abs(P[t]['dy']-e)<=1) and P[t]['s']==s and sim(P[t]['n'].split()[0]+' '+(P[t]['n'].split()+[''])[1],u.get('FirstName')or'')>.8 and sim(' '.join(P[t]['n'].split()[1:]),u.get('LastNameAtBirth')or'')>.8]
        if dup:also[dup[0]].append(i);rej['repeat (name)']+=1;continue
        t=len(P);used[q]=t
        P.append(dict(n=nm,s=s,g=p['g']+1,c=i,l=p['l'],b=[[dt(u.get('BirthDate')),u.get('BirthLocation')or'']] if b or u.get('BirthLocation') else [],d=[[dt(u.get('DeathDate')),u.get('DeathLocation')or'']] if e or u.get('DeathLocation') else [],u=[],by=b or None,dy=e or None,sib=[],f=[],a=[],st='w',fc=[],wt=u['Name'],r=0))
        kids[i].append(t);Q.append(t)
P[504]['fc'].append("WikiTree gives Mary Mascall's mother as Mary Fuller. Mascall here looks like a married name.")
P[161]['fc'].append("WikiTree gives his father as Jeremiah Faulkner (1716 to 1784), skipping the William entered here.")
for t,c in also.items():
    P[t]['also']=c
print('added',len(P)-n0,dict(rej));print('older than 1500 reachable',len(old))
print('differ');[print(' ',*x) for x in differ]
print('by gen',sorted(collections.Counter(p['g'] for p in P[n0:]).items()));print('line',collections.Counter(p['l'] for p in P[n0:]))
d['s']={k:sum(p['st']==k for p in P if p['g']) for k in('v','x','','w')};print(d['s'],len(P),'max g',max(p['g'] for p in P))
R=lambda g:[0,470,960,1420,1800][g] if g<5 else 1800+(g-4)*205
S=lambda g:([92,56,40,34,22]+[14]*40)[g]
K=collections.defaultdict(list)
for i,p in enumerate(P):K[p['c']].append(i)
def need(i):
    p=P[i];return max(S(p['g'])*2.5/R(p['g']) if p['g'] else 0,sum(map(need,K[i])))
print('span',need(0))
byw={p.get('wt'):i for i,p in enumerate(P) if p['st'] in('v','w')}
allp=collections.defaultdict(list)
for i,p in enumerate(P):
    if p['c']>=0:allp[i].append(p['c'])
    allp[i]+=p.get('also') or []
def desc(i,path):
    if i==0:yield path;return
    for c in dict.fromkeys(allp[i]):yield from desc(c,path+[c])
b=byw['Baillon-1'];D6=list(desc(b,[b]));best=max(D6,key=lambda r:(sum(P[i]['st'] in('v','w') for i in r)-len(r),-len(r)))
up=[];m=byw['Maillard-4']
while m!=b:up.append(m);m=P[m]['c']
kk=N['Capet-668'];
def find(a,z):
    q=deque([(a,[a])]);seen={a}
    while q:
        c,pth=q.popleft()
        if c==z:return pth
        for f in('Father','Mother'):
            x=str(A[c].get(f) or 0)
            if x in A and x not in seen:seen.add(x);q.append((x,pth+[x]))
pth=find(N['Maillard-4'],kk);cap=str(A[kk]['Father'])
if cap not in A:
    for v in get(dict(action='getPeople',keys='Capet-12',fields=F2))[0]['people'].values():A[str(v['Id'])]=v;cap=str(v['Id'])
W=lambda k:[((A[k].get('FirstName')or'')+' '+(A[k].get('LastNameAtBirth')or'')).strip(),y(A[k].get('BirthDate')),y(A[k].get('DeathDate')),A[k]['Name']]
d['royal']=dict(low=best[::-1]+up[::-1],high=[W(k) for k in pth[1:]+[cap]],n=len(D6))
print('ROYAL',len(D6),[P[i]['n'] for i in d['royal']['low']],d['royal']['high'],'gens',len(d['royal']['low'])-1+len(d['royal']['high']))
json.dump(d,open('work/data3.json','w'),ensure_ascii=False,separators=(',',':'))
roots=collections.Counter()
for i in range(n0,len(P)):
    j=i
    while P[j]['c']>=n0:j=P[j]['c']
    roots[(P[j]['c'])]+=1
print([(P[i]['n'],P[i]['by'],P[i]['wt'],P[i]['st'],c) for i,c in roots.most_common(25)])
print('oldest noble?',[ (A[k]['Name'],A[k].get('BirthDate')) for k in list(old)[:0]])
top=[k for k in old if y(A[k].get('BirthDate')) and y(A[k].get('BirthDate'))<1300][:25];print([(A[k].get('FirstName'),A[k].get('LastNameAtBirth'),A[k]['BirthDate'][:4]) for k in top])
json.dump(wt.cache,open(wt.C,'w'));json.dump(A,open('work/anc3.json','w'),ensure_ascii=False)

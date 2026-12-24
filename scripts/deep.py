"""Follow the lines behind the oldest French nobles in the tree to their end on WikiTree. Reads work/deep_raw.json, writes work/deep.json."""
import json,heapq,re,collections
D=json.load(open('work/deep_raw.json'));P=json.load(open('work/data3.json'))['p'];M=json.load(open('work/more.json'));C=json.load(open('content/checks.json'))
K=json.load(open('content/rulers.json'))
u=lambda s:(s or '').replace(' ','_');id_={u(v['Name']):k for k,v in D.items()}
Y=lambda v,f:int((v.get(f) or '0')[:4] or 0);MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
key={}
for p in P+M['add']:
    if p.get('wt') and p['st']!='x':key.setdefault(u(p['wt']),p)
def when(s):
    a=(s or '').split('-')
    if len(a)<3 or not int(a[0]):return ''
    return ' '.join(x for x in[str(int(a[2])) if int(a[2]) else '',MON[int(a[1])-1] if int(a[1]) else '',str(int(a[0]))] if x)
def event(v,k):
    a,b=when(v.get(k+'Date')),(v.get(k+'Location') or '').strip();return [[a,b]] if a or b else []
def name(v):
    f=(v.get('FirstName') or '').strip();m=(v.get('MiddleName') or '').strip();l=(v.get('LastNameAtBirth') or '').strip();c=(v.get('LastNameCurrent') or '').strip()
    if l in('Unknown','') and c not in('Unknown',''):l=c
    if f in('Unknown','','N.N.','NN') and l in('Unknown',''):return 'Name not known'
    if f in('Unknown','','N.N.','NN'):return ('Mother' if v.get('Gender')=='Female' else 'Father')+' not known by name ('+l+')'
    return re.sub(r'\s+',' ',f+('' if l in('Unknown','') else ' '+l))
# links read from published charts where WikiTree has no profile; "to" names the WikiTree parents they join
H={h['id']:h for h in json.load(open('content/charts.json'))};byc=collections.defaultdict(list)
for h in H.values():byc[h['c']].append(h)
P_=lambda n:key.get(n)
# which existing people sit behind Anne Couvent only
cou=set();todo=['Couvent-6']
while todo:
    n=todo.pop()
    if n in cou:continue
    cou.add(n);v=D[id_[n]];todo+=[u(D[str(v[f])]['Name']) for f in('Father','Mother') if str(v.get(f)) in D and u(D[str(v[f])]['Name']) in key]
out={};also=[];gap='Reached only through Anne Couvent. One historian questions the Joyeuse family part of her line.'
def links(n):
    for h in byc.get(n,[]):yield h['id'],h,''
    for t in H.get(n,{}).get('to',[]):yield t,D[id_[t]],''
    v=D.get(id_.get(n))
    if not v:return
    for f in('Father','Mother'):
        q=D.get(str(v.get(f)))
        if not q:continue
        s=str((v.get('DataStatus') or {}).get(f) or '') if isinstance(v.get('DataStatus'),dict) else ''
        if s=='5':continue
        if u(q['Name'])=='Ferrand-36':yield 'Ferrand-36',dict(q,fc='WikiTree gives him a birth year of 1600, which cannot be right. The 2023 article has him married about 1609.',BirthDate=''),'';continue
        a,b=Y(v,'BirthDate'),Y(q,'BirthDate');why=''
        if s=='10':why='WikiTree marks this parent link as uncertain.'
        elif a and b and not 11<=a-b<=(90 if f=='Father' else 60):why=f'Dates conflict: the child is recorded as born in {a} and this parent in {b}.'
        yield u(q['Name']),q,why
def run(heap,mode):
    n_=0
    while heap:
        g,_,n=heapq.heappop(heap);me=out.get(n)
        for q,v,why in links(n):
            if q in key:continue                       # already in the tree
            if q in out:
                if out[q]['c']!=n and [q,n] not in also and out[q]['st']!='new':also.append([q,n])
                continue
            if why and mode<2:late.append((g,len(late),n));continue
            if q in H:v=dict(Name='',FirstName=v['n'],Gender={'M':'Male','F':'Female'}[v['s']],fc=v['fc'])
            by,dy=Y(v,'BirthDate') or None,Y(v,'DeathDate') or None
            old=(by or (dy-40 if dy else 9999))<600 or (me and me['st']=='m')
            st='m' if old else 'x' if why or (me and me['st']=='x') else 'w'
            fc=([v['fc']] if v.get('fc') else [])+([why] if why else [])
            if st=='x' and not why:fc+=['Reached only through an uncertain link further down.']
            if st=='m':fc.append('Before about 600, records and legend run together. Treat this person as unproven.')
            if st=='w' and (mode==1 or me and gap in me['fc']):fc.append(gap)
            nm=K.get(q);t=name(v)
            out[q]=dict(n=nm or t,s={'Male':'M','Female':'F'}.get(v.get('Gender'),''),g=g+1,c=n,l=(me or P_(n))['l'],b=event(v,'Birth'),d=event(v,'Death'),u=[],by=by,dy=dy,sib=[],f=[],a=[t] if nm and nm!=t else [],fc=fc,st=st,wt='' if q in H else q,id=q)
            if nm:out[q]['k']=1
            n_+=1;heapq.heappush(heap,(g+1,n_,q))
late=[]
good=[(P_(n)['g'],i,n) for i,n in enumerate(key) if (n in id_) and n not in cou and P_(n)['st'] in('v','w')]
heapq.heapify(good);run(good,0)
c=[(key[n]['g'],i,n) for i,n in enumerate(cou)]+[(o['g'],10**6+i,n) for i,(n,o) in enumerate(list(out.items()))];heapq.heapify(c);run(c,1)
heapq.heapify(late);l2=late;late=[];run(l2,2)
# rerun so that people found late get their own certain parents
z=[(o['g'],i,n) for i,(n,o) in enumerate(list(out.items()))];heapq.heapify(z);run(z,2)
also=[[a,b] for i,(a,b) in enumerate(also) if [a,b] not in also[:i]] if len(also)<9000 else also
A=sorted(out.values(),key=lambda p:p['g'])
json.dump(dict(add=A,also=also),open('work/deep.json','w'),ensure_ascii=False)
print(len(A),'people',collections.Counter(p['st'] for p in A),'deepest',max(p['g'] for p in A),{s:max(p['g'] for p in A if p['st']==s) for s in 'wxm'},'also',len(also),'rulers',sum(p.get('k',0) for p in A),'of',len(K),[k for k in K if k not in out and k not in key][:20])

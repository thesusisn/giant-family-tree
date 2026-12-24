"""Build the site's data files in private/site (or, with --public, data with living people hidden)."""
import json,sys,os,re,hashlib,shutil,collections
sys.path.insert(0,'scripts');import tidy
pub='--public' in sys.argv;out='data' if pub else 'private/site/data';os.makedirs(out,exist_ok=True)
d=json.load(open('work/data3.json'));P=d['p']
if pub:
    from publish import redact;redact(d)
L=json.load(open('work/loc.json'));T=json.load(open('work/text.json'));S=json.load(open('work/sel.json'))
for f,o in(('work/newtext.json',T),('work/newloc.json',L)):
    if os.path.exists(f):o.update(json.load(open(f)))
# facts from family papers: edits by person index, new people, texts, scans, stories, chapters. The public build reads only content/family.json
F='content/family.json' if pub else 'private/family.json';X=json.load(open(F)) if os.path.exists(F) else {}
for i,e in X.get('edit',{}).items():P[int(i)].update(e)
for e in X.get('add',[]):P.append(dict(dict(b=[],d=[],u=[],by=None,dy=None,sib=[],f=[],a=[],st='c',fc=[]),**e))
for i,n in X.get('note',{}).items():P[int(i)]['fc']=P[int(i)]['fc']+n
L.update(X.get('places',{}))
u=lambda s:(s or '').replace(' ','_')
# people found in the second check (work/ext.py); a child is an index or a WikiTree name, so it is looked up once everyone is in
al=[]
for f in['work/more.json','private/more.json','work/more2.json']:
    if os.path.exists(f):m=json.load(open(f));P+=m['add'];al+=m['also']
# Beatrice Ford's side: '+n' means the n-th person added here
FD=json.load(open('content/ford.json'));n0=len(P);fx=lambda c:n0+int(c) if isinstance(c,str) and c[0]=='+' else c
for e in FD['add']:P.append(dict(dict(l=1,b=[],d=[],u=[],by=None,dy=None,sib=[],f=[],a=[],st='',fc=[]),**{**e,'c':fx(e['c'])}))
for i,e in FD['edit'].items():P[int(i)].update(e)
for i,n in FD['note'].items():P[int(i)]['fc']=P[int(i)]['fc']+n
for i,n in X.get('late',{}).items():P[int(i)]['fc']=P[int(i)].get('fc',[])+n  # family notes for people whose notes ford.json replaces
L.update({k:v for k,v in FD['places'].items() if k not in L})
X.setdefault('bios',{}).update({**FD['bios'],**{str(fx(i)):b for i,b in FD['addbio'].items()}})
# mom's Lausier and Dionne side, and corrections to her grandparents
MM=json.load(open('content/mom.json'));n1=len(P);mx=lambda c:n1+int(c) if isinstance(c,str) and c[0]=='+' else c
for e in MM['add']:P.append(dict(dict(b=[],d=[],u=[],sib=[],f=[],a=[]),**{**e,'c':mx(e['c'])}))
for i,e in MM['edit'].items():P[int(i)].update(e);P[int(i)].pop('hid',None)
for i,c in MM['also']:P[mx(i)].setdefault('also',[]).append(mx(c))
for i,n in MM['note'].items():P[int(i)].setdefault('fc',[]).extend(n)
L.update({k:v for k,v in MM['places'].items() if k not in L})
X.setdefault('bios',{}).update({str(mx(i)):b for i,b in MM['bios'].items()})
for i,b in X['bios'].items():b[2:]=[1]  # written here, not copied from WikiTree
X['stories']=X.get('stories',[])+[dict(e,p=[fx(i) for i in e['p']]) for e in FD['stories']]
for x in X.get('scans',[]):
    if x['file']=='ellen-thomas.webp':x['who']=[n0+4]
    if x['file']=='ds-ford.webp':x['who']=[21,n0];x['t']='“Over 40 years in the printing trade”: D.S. Ford, Reservoir Street, Sydney, 1925'
CH=json.load(open('content/checks.json'))
for i,(w,n) in CH['match'].items():P[int(i)].update(wt=w,st='v');P[int(i)].setdefault('fc',[]).append(n)
for i,n in CH['note'].items():P[int(i)].setdefault('fc',[]).extend(n)
for i,e in CH['fix'].items():P[int(i)].update(e)
key={}
for i,p in enumerate(P):
    if p.get('wt') and p['st']!='x':key.setdefault(u(p['wt']),i)
at=lambda c:key[u(c)] if isinstance(c,str) else c
for p in P:p['c']=at(p['c'])
for k,c in al:
    p=P[at(k)];c=at(c)
    if c!=p['c'] and c not in p.setdefault('also',[]):p['also'].append(c)
# a closer route was found: hang the person there, keep the old route as a second one
for w,c in CH['move']:
    c=at(c);i=key[w];o=P[i]['c'];P[i]['c']=c;P[i].setdefault('also',[]).append(o);todo=[(i,P[c]['g']+1)]
    while todo:
        j,g=todo.pop();P[j]['g']=g;todo+=[(k,g+1) for k,q in enumerate(P) if k and q['c']==j]
for i,p in enumerate(P):assert i==0 or P[p['c']]['g']==p['g']-1,(i,p['n'],p['g'],P[p['c']]['g'])
# a doubtful link makes everyone behind it doubtful, unless they are also reached another way
for r,n in CH['doubt'].items():
    r=int(r);P[r].update(st='x',fc=[n]);d['bad'].append(r);hit=True
    while hit:
        hit=False
        for i,p in enumerate(P):
            if i and p['st'] in('v','w','','r') and all(P[c]['st']=='x' for c in[p['c'],*p.get('also',[])]) and any(c==r or P[c].get('via')==r for c in[p['c'],*p.get('also',[])]):p.update(st='x',via=r,fc=[f"This branch hangs on a doubtful link at {P[r]['n']}."]);hit=True
# the lines behind the oldest nobles, followed to their end (scripts/deep.py)
DP=json.load(open('work/deep.json'));sp={}
for i,p in enumerate(P):
    if p.get('wt') and p['st']!='x':sp.setdefault(u(p['wt']),i)
for p in DP['add']:sp[p['id']]=len(P);P.append(dict(p,far=1))
for p in P:
    if p.get('far'):q=P[sp[p['c']]] if isinstance(p['c'],str) else P[p['c']];p['g']=q['g']+1
for p in P:
    if p.get('far'):p['c']=sp[p['c']];assert P[p['c']]['g']==p['g']-1,p['n']
for k,c in DP['also']:
    if sp[c]!=P[sp[k]]['c']:P[sp[k]].setdefault('also',[]).append(sp[c])
import sane
LG=sane.fix(P,json.load(open('content/sane.json')))
if not pub:json.dump(LG,open('work/sane.log.json','w'),ensure_ascii=False,indent=0)
print({k:v if isinstance(v,int) else len(v) for k,v in LG.items()})
d['s']=dict(collections.Counter(p['st'] for p in P[1:] if not p.get('cut')))
by={}
for i,p in enumerate(P):
    if not p.get('cut') and p.get('wt') and p['st'] in('v','w'):by.setdefault(u(p['wt']),i)
# what a fresh comparison with WikiTree showed (scripts/audit.py)
for w,n in json.load(open('content/audit.json')).items():
    for p in P:
        if u(p.get('wt'))==w and p['st'] in('v','w','m'):p['fc']=p['fc']+[t for t in n if t not in p['fc']]
# places: merge names that sit on the same spot
PL=[];ix={}
def place(s):
    if s not in L:return -1
    la,lo,n=L[s];n=n or re.split(r'[,(]',s)[0].strip()
    k=(round(la/.02),round(lo/.03)) if '(region)' not in n else n
    if k not in ix:ix[k]=len(PL);PL.append([n,la,lo])
    return ix[k]
def ev(l):return [[a,tidy.spot(b),place(b)] for a,b in l]
def line(f,rows):open(f'{out}/{f}','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]\n')
R=[];rec=collections.defaultdict(list)
name=lambda x:hashlib.md5(x['ImageName'].encode()).hexdigest()[:10]+'.webp'
def date(x):
    z=(x['Date'] or '0000-00-00').split('-')
    if len(z)<3 or z[0]=='0000':return ''
    M='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split();return ' '.join(q for q in[str(int(z[2])) if int(z[2]) else '',M[int(z[1])-1] if int(z[1]) else '',str(int(z[0]))] if q)
S.sort(key=lambda x:(x['Date'] or '0000')[:4]=='0000' and '9999' or x['Date'])
img={}
for x in S:
    who=[by[u(k)] for k in x['who'] if u(k) in by]
    if not who:continue
    t=re.sub(r'\s+',' ',x['Title'] or '').strip(' .');t=re.sub(r' Image \d+$','',t)
    for w in who:rec[w].append(len(R))
    img[x['ImageName']]=len(R)
    r=min(1,1100/max(int(x['Width']),int(x['Height'])))
    R.append([name(x),t,x['kind'],date(x),round(int(x['Width'])*r),round(int(x['Height'])*r),who,x['ImageName']])
for x in X.get('scans',[]):
    for w in x['who']:rec[w].append(len(R))
    img[x['file']]=len(R);R.append([x['file'],x['t'],x['kind'],x['date'],*x['size'],x['who'],''])
line('records.json',R)
shown=lambda n:tidy.name(n.replace('✔',' ').replace('💍','').replace('  ',' ').split(';')[0].strip(' #'))
old={p['n']:shown(p['n']) for p in P if tidy.name(p['n'])!=p['n'] and len(p['n'])>8}
def note(t):
    for a,b in old.items():t=t.replace(a,b)
    return re.sub(r"(?<=\w)'(?=\w)",'’',t)
rows=[]
for i,p in enumerate(P):
    q=dict(n=shown(p['n']),s=p['s'],g=p['g'],c=p['c'],l=p['l'],by=p['by'],dy=p['dy'],st=p['st'],b=ev(p['b']),d=ev(p['d']),u=ev(p['u']))
    if p.get('hid'):q['hid']=1
    for k in('far','k'):
        if p.get(k):q[k]=1
    for k in('sib','a','wt','also'):
        if p.get(k):q[k]=p[k]
    f=p['fc']+p['f']
    if f:q['fc']=[note(t) for t in f]
    if rec.get(i):q['r']=rec[i]
    rows.append(q)
line('people.json',rows);line('places.json',PL)
B=X.get('bios',{})
neat=lambda x:[[tidy.text(t) for t in x[0]],*x[1:]]
if not pub:line('bios.json',[B[str(i)] if str(i) in B else neat(T.get(u(p.get('wt')),[[],[]])) if p['st'] in('v','w') else [[],[]] for i,p in enumerate(P)])
if pub:json.dump(B,open(f'{out}/bios.json','w'),ensure_ascii=False,indent=0)
st=json.load(open('content/stories.json'));ch=json.load(open('content/chapters.json'))
st+=X.get('stories',[]);st.sort(key=lambda s:s['y'])
for c in X.get('chapters',[]):ch.insert(c.pop('at'),c)
# leave out stories about people who turned out to be doubtful
out_={u(p.get('wt')) for p in P if p['st']=='x'}-set(by);gone=[s for s in st if any((isinstance(k,str) and k in out_) or (isinstance(k,int) and P[k].get('cut')) for k in s['p'])];st=[s for s in st if s not in gone];print('stories left out',[(s['y'],s['t'],s['p']) for s in gone])
for s in st:
    miss=[k for k in s['p'] if isinstance(k,str) and k not in by];assert not miss,miss
    s['p']=[by[k] if isinstance(k,str) else k for k in s['p']]
    if s.get('i'):
        if s['i'] not in img:print('no image',s['i'],[k for k in img if k.startswith(s['i'].rsplit('.',1)[0].rsplit('-',1)[0])][:6]);s.pop('i')
        else:s['i']=img[s['i']]
for c in ch:
    if c.get('i'):
        assert c['i'] in img,c['i'];c['i']=img[c['i']]
    c['b']=[re.sub(r'\[([^|\]]+)\|([^\]]+)\]',lambda m:f"[{m[1]}|{m[2][1:] if m[2][0]=='#' else by[m[2]]}]",t).replace('{N}',format(sum(1 for p in P if not p.get('cut'))-1,',')).replace('{johann}','[Johann Hamm|7]').replace('{elizabeth}','[Elizabeth Wiens|8]').replace('{deep}',str(max(p['g'] for p in P if not p.get('cut')))).replace('{royal}','[See each line|royal]') for t in c['b']]
def low(i):
    o=[]
    while i:o.append(i);i=P[i]['c']
    return [0]+o[::-1]
RY=[dict(r,low=low(by[r['top']])+[sp[w] for w in r['high']],high=[]) for r in json.load(open('content/royal.json'))]
for r in RY:
    for a,b in zip(r['low'],r['low'][1:]):assert a in[P[b]['c'],*P[b].get('also',[])],(P[a]['n'],P[b]['n'])
json.dump(dict(stories=st,chapters=ch,royal=RY,stat=d['s'],bad=d['bad'],img=not pub),open(f'{out}/story.json','w'),ensure_ascii=False,indent=0)
if not pub:
    import base64
    os.makedirs('private/site/img',exist_ok=True)
    for n in range(0,len(R),20):
        rows=['"data:image/webp;base64,'+base64.b64encode(open(f'{sys.argv[1]}/{r[0]}' if r[7] else f'private/scans/{r[0]}','rb').read()).decode()+'"' for r in R[n:n+20]]
        open(f'private/site/img/p{n//20}.json','w').write('[\n'+',\n'.join(rows)+'\n]\n')
NP=sane.squeeze(out,P,[1212,450,1822,1346,160])
print(NP,'people',len(PL),'places',len(R),'records',{f:os.path.getsize(f'{out}/{f}')//1000 for f in os.listdir(out)})

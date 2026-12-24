"""Build the site's data files in private/site (or, with --public, data with living people hidden)."""
import json,sys,os,re,hashlib,shutil,collections
sys.path.insert(0,'scripts')
pub='--public' in sys.argv;out='data' if pub else 'private/site/data';os.makedirs(out,exist_ok=True)
d=json.load(open('work/data3.json'));P=d['p']
if pub:
    from publish import redact;redact(d)
L=json.load(open('work/loc.json'));T=json.load(open('work/text.json'));S=json.load(open('work/sel.json'))
u=lambda s:(s or '').replace(' ','_')
by={}
for i,p in enumerate(P):
    if p.get('wt') and p['st'] in('v','w'):by.setdefault(u(p['wt']),i)
# places: merge names that sit on the same spot
PL=[];ix={}
def place(s):
    if s not in L:return -1
    la,lo,n=L[s];n=n or re.split(r'[,(]',s)[0].strip()
    k=(round(la/.02),round(lo/.03)) if '(region)' not in n else n
    if k not in ix:ix[k]=len(PL);PL.append([n,la,lo])
    return ix[k]
def ev(l):return [[a,b,place(b)] for a,b in l]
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
line('records.json',R)
rows=[]
for i,p in enumerate(P):
    q=dict(n=p['n'].replace('✔',' ').replace('💍','').replace('  ',' ').split(';')[0].strip(' #'),s=p['s'],g=p['g'],c=p['c'],l=p['l'],by=p['by'],dy=p['dy'],st=p['st'],b=ev(p['b']),d=ev(p['d']),u=ev(p['u']))
    if p.get('hid'):q['hid']=1
    for k in('sib','a','wt','also'):
        if p.get(k):q[k]=p[k]
    f=p['fc']+p['f']
    if f:q['fc']=f
    if rec.get(i):q['r']=rec[i]
    rows.append(q)
line('people.json',rows);line('places.json',PL)
if not pub:line('bios.json',[T.get(u(p.get('wt')),[[],[]]) if p['st'] in('v','w') else [[],[]] for p in P])
st=json.load(open('content/stories.json'));ch=json.load(open('content/chapters.json'))
for s in st:
    miss=[k for k in s['p'] if k not in by];assert not miss,miss
    s['p']=[by[k] for k in s['p']]
    if s.get('i'):
        if s['i'] not in img:print('no image',s['i'],[k for k in img if k.startswith(s['i'].rsplit('.',1)[0].rsplit('-',1)[0])][:6]);s.pop('i')
        else:s['i']=img[s['i']]
for c in ch:
    if c.get('i'):
        assert c['i'] in img,c['i'];c['i']=img[c['i']]
    c['b']=[re.sub(r'\[([^|\]]+)\|([^\]]+)\]',lambda m:f"[{m[1]}|{by[m[2]]}]",t).replace('{N}',format(len(P)-1,',')).replace('{johann}','[Johann Hamm|7]').replace('{elizabeth}','[Elizabeth Wiens|8]').replace('{royal}','[See the full line|royal]') for t in c['b']]
json.dump(dict(stories=st,chapters=ch,royal=d['royal'],stat=d['s'],bad=d['bad'],img=not pub),open(f'{out}/story.json','w'),ensure_ascii=False,indent=0)
if not pub:
    import base64
    os.makedirs('private/site/img',exist_ok=True)
    for n in range(0,len(R),20):
        rows=['"data:image/webp;base64,'+base64.b64encode(open(f'{sys.argv[1]}/{r[0]}','rb').read()).decode()+'"' for r in R[n:n+20]]
        open(f'private/site/img/p{n//20}.json','w').write('[\n'+',\n'.join(rows)+'\n]\n')
print(len(P),'people',len(PL),'places',len(R),'records',{f:os.path.getsize(f'{out}/{f}')//1000 for f in os.listdir(out)})

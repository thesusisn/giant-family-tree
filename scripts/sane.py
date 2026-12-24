"""Take out what cannot be true: wrong parents, impossible links, twins of the same person, guessed years that clash."""
import json,re
from collections import defaultdict,deque
MON=re.compile(r'\d.*[A-Za-z]{3}.*\d{3,4}|\d{3,4}-\d\d-\d\d')
def soft(p,k):return not any(MON.search(e[0]) and not re.match(r'(?i)(abt|about|bef|before|aft|after|circa|ca|between|est)',e[0].strip()) for e in p[k])
def life(p):return p['n'].replace('UNKNOWN','').strip()
def wrong(a,b):
    """a is the parent, b the child. Gives (kind, how far out, words)"""
    r=[];m=a['s']=='M'
    if a['by'] and b['by']:
        k=b['by']-a['by']
        if k<=0:r.append(('bb',12-k,f"born in {a['by']}, not before the child ({b['by']})"))
        elif k<13:r.append(('bb',12-k,f"born in {a['by']}, only {k} years before the child"))
        elif k>(75 if m else 50):r.append(('bb',k-(75 if m else 50),f"born in {a['by']}, {k} years before the child"))
    if a['dy'] and b['by'] and a['dy']<b['by']-(1 if m else 0):r.append(('db',b['by']-a['dy'],f"died in {a['dy']}, before the child was born in {b['by']}"))
    return r
def fix(P,F):
    log=dict(out=[],cut=[],year=[],twin=[]);say=lambda i,t:P[i].setdefault('fc',[]).append(t) if t not in P[i].get('fc',[]) else None
    for i,e in F['edit'].items():P[int(i)].update(e)
    E={}
    for i in range(1,len(P)):
        for c in [P[i]['c']]+P[i].get('also',[]):E.setdefault((i,c),1)
    # the same person entered twice
    tw={int(a):b for a,b in F['same'].items()};to=lambda i:tw.get(i,i)
    E={(to(a),to(c)):1 for a,c in E if to(a)!=to(c)}
    for a,b in tw.items():log['twin'].append((P[a]['n'],P[b]['n']));P[a]['cut']=1
    # links found to be wrong or without any support, in the part of the tree that came from the family file
    for a,c in list(E):
        if P[a]['st']=='x' and not P[a].get('far') and P[c]['st']!='x':
            del E[a,c];why=next((t for t in P[a].get('fc',[]) if re.match('Wrong|Doubtful|Probably',t)),'')
            why=re.sub(r'^(Doubtful link|Wrong (parents?|mother|father)|Probably the wrong (father|mother))\. ','',why)
            say(c,f"{P[a]['n']} was entered as a parent. I took this out. {why}".strip());log['out'].append((P[a]['n'],P[c]['n']))
    # impossible dates
    def drop(a,c,t):
        E.pop((a,c),None);say(c,f"{life(P[a])} was listed as a parent, but was {t}. I took the link out.");log['cut'].append((a,P[a]['n'],c,P[c]['n'],t))
    for a,c in list(E):
        w=wrong(P[a],P[c])
        if w and max(x[1] for x in w)>(5 if 'x' in(P[a]['st'],P[c]['st']) else 37):drop(a,c,w[0][2])
    while 1:
        n=defaultdict(int);bad=[]
        for a,c in E:
            for k,_,t in wrong(P[a],P[c]):
                bad.append((a,c,t))
                for f in((a,'by' if k=='bb' else 'dy'),(c,'by')):
                    if soft(P[f[0]],f[1][0]):n[f]+=1
        for i,p in enumerate(P):
            if not p.get('cut') and p['by'] and p['dy'] and p['dy']-p['by']>100:
                for k in('by','dy'):
                    if soft(p,k[0]):n[i,k]+=1
        if not bad and not n:break
        if n:
            i,k=max(n,key=lambda f:(n[f],-P[f[0]]['g'],f[1]=='by',f[0]));p=P[i];o=p[k];p[k]=None;q=k[0]
            p[q]=[['',e[1]] for e in p[q] if e[1]]
            say(i,f"{'WikiTree' if p.get('wt') else 'The family file'} gives {o} as the year of {'birth' if q=='b' else 'death'}. It clashes with the dates of close family, so I left it out.");log['year'].append((i,p['n'],k,o))
        else:
            a,c,t=bad[0];drop(a,c,t)
    # shortest way from everybody to you, which also sets the generation
    par=defaultdict(list)
    for a,c in E:par[c].append(a)
    P[0]['g']=0;seen={0};q=deque([0])
    for i in range(1,len(P)):P[i]['also']=[]
    old={i:P[i]['c'] for i in range(len(P))};lv=[0]
    while lv:
        up=defaultdict(list)
        for c in lv:
            for a in par[c]:
                if a not in seen:up[a].append(c)
        for a,cs in up.items():
            c=old[a] if old[a] in cs else cs[0];P[a]['c']=c;P[a]['g']=P[c]['g']+1
            if P[a]['g']>2:P[a]['l']=P[c]['l']
            seen.add(a)
        lv=list(up)
    for a,c in E:
        if a in seen and c in seen and P[a]['c']!=c:P[a]['also'].append(c)
    for i in range(len(P)):
        if i not in seen:P[i]['cut']=1
    # nobody is doubtful only because of a link that is gone
    for i,p in enumerate(P):
        if i and not p['also']:p.pop('also')
    log['gone']=sum(1 for p in P if p.get('cut'));return log
def squeeze(out,P,picks):
    """leave the removed people out of the files and number the rest again"""
    m={};n=0
    for i,p in enumerate(P):
        if not p.get('cut'):m[i]=n;n+=1
    rd=lambda f:json.load(open(f'{out}/{f}'));line=lambda f,r:open(f'{out}/{f}','w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in r)+'\n]\n')
    R=rd('people.json');rows=[]
    for i,r in enumerate(R):
        if i in m:
            r['c']=m[r['c']] if i else -1
            if 'also' in r:r['also']=[m[c] for c in r['also']]
            rows.append(r)
    line('people.json',rows)
    r=rd('records.json')
    for x in r:x[6]=[m[i] for i in x[6] if i in m]
    line('records.json',r);b=rd('bios.json')
    if isinstance(b,list):line('bios.json',[x for i,x in enumerate(b) if i in m])
    else:json.dump({str(m[int(i)]):x for i,x in b.items() if int(i) in m},open(f'{out}/bios.json','w'),ensure_ascii=False,indent=0)
    s=rd('story.json')
    for x in s['stories']:x['p']=[m[i] for i in x['p'] if i in m]
    for c in s['chapters']:c['b']=[re.sub(r'\[([^|\]]+)\|(\d+)\]',lambda k:f'[{k[1]}|{m[int(k[2])]}]' if int(k[2]) in m else k[1],t) for t in c['b']]
    for x in s['royal']:x['low']=[m[i] for i in x['low']]
    s['bad']=[m[i] for i in s['bad'] if i in m];s['pick']=[m[i] for i in picks if i in m];s['out']=len(P)-n
    json.dump(s,open(f'{out}/story.json','w'),ensure_ascii=False,indent=0);return n

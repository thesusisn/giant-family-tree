"""Compare every WikiTree match in the built tree with a fresh WikiTree download (work/live.json). Writes notes to content/audit.json, by WikiTree name."""
import json,collections
D,R=json.load(open('work/live.json'));P=json.load(open('private/site/data/people.json'))
u=lambda s:(s or '').replace(' ','_');A=collections.defaultdict(list);n=collections.Counter()
live=lambda p:D.get(str((R.get(u(p.get('wt'))) or {}).get('Id')))
her=lambda p:'her' if p['s']=='F' else 'his'
for i,p in enumerate(P):
    v=live(p)
    if not v or p['st'] not in('v','w','m'):continue
    k=u(p['wt']);old=' '.join(f for f in p.get('fc',[]) if not f.startswith(('WikiTree now gives','WikiTree marks','WikiTree does not name','The dates cannot')))
    for f,q,w in(('BirthDate','by','birth'),('DeathDate','dy','death')):
        y=int((v.get(f) or '0')[:4])
        if y and p[q] and abs(y-p[q])>2 and str(y) not in old:A[k].append(f"WikiTree now gives {her(p)} {w} as {y}. This tree says {p[q]}.");n['date']+=1
    for c in[p['c'],*p.get('also',[])]:
        q=P[c];z=live(q)
        if not z:continue
        f='Father' if p['s']=='M' else 'Mother';s=str((z.get('DataStatus') or {}).get(f))
        if str(z.get(f))!=str(v['Id']) and not z.get(f):A[k].append(f"WikiTree does not name {'a father' if f=='Father' else 'a mother'} for {q['n']} now, so this step rests on the family tree alone.");n['link']+=1
        elif s=='10':
            if 'uncertain' not in old:A[k].append(f"WikiTree marks the step down to {q['n']} as uncertain.")
            n['uncertain']+=1
        a=q['by'] and p['by'] and q['by']-p['by']
        if (a and a<12) or (p['dy'] and q['by'] and p['dy']<q['by']-1):
            if 'conflict' not in old and 'dates make' not in old:A[k].append(f"The dates cannot all be right: {q['n']} is given as born in {q['by']}, but this parent as {'born in %d'%p['by'] if a and a<12 else 'dead by %d'%p['dy']}.")
            n['impossible']+=1
json.dump({k:sorted(set(v)) for k,v in sorted(A.items())},open('content/audit.json','w'),ensure_ascii=False,indent=0)
print(dict(n),len(A),'people')
T=json.load(open('private/site/data/story.json'))
for r in T['royal']:
    for c,i in zip(r['low'],r['low'][1:]):
        if u(P[i].get('wt')) in A:print(r['id'],P[i]['g'],P[i]['n'],A[u(P[i]['wt'])])

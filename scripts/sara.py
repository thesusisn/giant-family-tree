"""Sara LaPointe's mother, Julie Ouellet, and her ancestors, from a WikiTree download (work/ouellet.json). Writes work/more2.json."""
import json,collections
D=json.load(open('work/ouellet.json'));u=lambda s:s.replace(' ','_');M='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
P=json.load(open('work/data3.json'))['p'];ck=json.load(open('content/checks.json'))
have={u(p['wt']) for f in[P,json.load(open('work/more.json'))['add']] for p in f if p.get('wt') and p['st']!='x'}|{w for w,_ in ck['match'].values()}
def when(s):
    a=(s or '').split('-')
    if len(a)<3 or not int(a[0]):return ''
    return ' '.join(x for x in[str(int(a[2])) if int(a[2]) else '',M[int(a[1])-1] if int(a[1]) else '',str(int(a[0]))] if x)
def ev(v,k):
    a,b=when(v.get(k+'Date')),v.get(k+'Location') or '';return [[a,b]] if a or b else []
Y=lambda v,k:int((v.get(k) or '0')[:4]) or None
add=[];also=[];seen=set();q=[([k for k,v in D.items() if v['Name']=='Ouellet-2061'][0],44,6)]
for k,c,g in q:
    v=D[k];n=u(v['Name'])
    if n in have or n in seen:also.append([n,c]);continue
    seen.add(n);nm=' '.join(x for x in[v.get('FirstName'),v.get('LastNameAtBirth')] if x and x!='Unknown')
    add.append(dict(n=nm,s='F' if v.get('Gender')=='Female' else 'M',g=g,c=c,l=2,b=ev(v,'Birth'),d=ev(v,'Death'),u=[],by=Y(v,'BirthDate'),dy=Y(v,'DeathDate'),sib=[],f=[],a=[],fc=[],st='w',wt=n))
    for f in('Father','Mother'):
        if str(v.get(f)) in D and str((v.get('DataStatus') or {}).get(f)) not in('10','5'):q.append((str(v[f]),n,g+1))
json.dump(dict(add=add,also=also),open('work/more2.json','w'),ensure_ascii=False)
print(len(add),'new',len(also),'already in the tree',[(p['n'],p['by'],p['g']) for p in add][:12])

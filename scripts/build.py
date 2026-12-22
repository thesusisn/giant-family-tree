import json,re,collections,math
exec(open('scripts/q.py').read().split("print('gens'")[0])
def clean(s):
    s=s.replace('\u200e','').replace('\\','/')
    s=re.sub(r'\*+','',s);s=re.sub(r'\s*\.\s*\d+th ggf','',s);s=re.sub(r'\s+\d{4,6}-?$','',s)
    s=re.sub(r'\s+',' ',s).strip()
    return ' '.join(w.capitalize() if w.isupper() and len(w)>3 else w for w in s.split())
def clean2(raw):
    s=clean(raw)
    s=s.lstrip('- ').replace('"','')
    s=re.sub(r'\.? (Married|Metis).*$','',s)
    s=re.sub(r'\s+(\d+\. )?\d+(st|nd|rd|th) (Great|cousin).*$','',s,flags=re.I)
    s=re.sub(r'\s+Convict$','',s)
    s=re.sub(r'\s+\d+\.?$','',s)
    s=re.sub(r'\s+\d+(st|nd|rd|th) GG[FM]?$','',s,flags=re.I)
    return s.strip(' .')
def evs(i,t):
    o=[]
    for e in I[i]['ev']:
        if e['t']==t:
            x=[re.sub(r'\s+',' ',e.get(k,'').replace('\u200e','')).strip(' ,') for k in('DATE','PLAC')]
            x=[x[0] if not x[0].isupper() else x[0].title(),x[1]]
            if any(x) and x not in o:o.append(x)
    return o
# single-path tree
child={};extra=[];order=[root];seen={root}
for i in order:
    alt=par[i]
    for n,a in enumerate(alt):
        for p in a:
            if p not in I: continue
            if p in seen:
                if child.get(p)!=i: extra.append((i,p))
            elif n==0: child[p]=i;seen.add(p);order.append(p)
            else: child[p]=i;seen.add(p);order.append(p)
ix={i:n for n,i in enumerate(order)}
g={root:0}
for i in order[1:]: g[i]=g[child[i]]+1
gp=[p for a in par[root] for q in a for b in par[q] for p in b]
line={}
for i in order[1:]:
    line[i]=gp.index(i) if i in gp else (line.get(child[i],-1) if child[i]!=root else -1)
flag=collections.defaultdict(list)
for i in order:
    for a in par[i]:
        for p in a:
            if p in I:
                x,y=yr(p,'BIRT'),yr(i,'BIRT');dd=yr(p,'DEAT')
                if x and y and y-x<13: m=f"Dates conflict: {clean(nm(p))} is recorded as born {x}, but child {clean(nm(i))} as born {y}.";flag[p].append(m);flag[i].append(m)
    if len({nm(a[1]) for a in par[i] if a[1]})>1: flag[i].append("Two possible mothers are recorded: "+" and ".join(clean(nm(a[1])) for a in dict.fromkeys(par[i]))+".")
out=[]
for i in order:
    sib=[]
    for a in par[i]:
        for p in a:
            for k in kids.get(p,[]):
                if k!=i and k in I and k not in sib and nm(k)!='Riviere Du Loup': sib.append(k)
    out.append(dict(n=clean2(nm(i)),s=I[i].get('sex','')[:1],g=g[i],c=ix[child[i]] if i in child else -1,l=line.get(i,-1),
      b=evs(i,'BIRT'),d=evs(i,'DEAT'),u=evs(i,'BURI'),by=yr(i,'BIRT'),dy=yr(i,'DEAT'),
      sib=[[clean(nm(k)),yr(k,'BIRT'),yr(k,'DEAT')] for k in sib if k not in seen],f=flag[i],
      a=sorted({clean(x.replace('/',' ')) for x in I[i]['names']}-{clean2(nm(i))})))
json.dump({'p':out,'x':[[ix[a],ix[b]] for a,b in extra]},open('work/data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),extra,[ (nm(x),collections.Counter(line.values())[n]) for n,x in enumerate(gp)])
def ctry(p):
    p=p.lower()
    for k,r in [('Russia/Ukraine','russia|ukrain|südruss|molots|chort'),('Prussia/Poland','pruss|poland|polen|danzig|preuss'),('Netherlands','netherl|pays-bas|nederl|holland'),('Germany','german|allem|deutsch|hesse'),('Australia','austral|nsw'),('Ireland','ireland'),('Scotland','scotland'),('England','england|united kingdom|sussex|cambr|dorset|lanca'),('New France/Quebec','qu[eé]|new france|nouvelle france'),('New Brunswick/Acadia','brunsw|acadi|nova|n-b'),('Maine','maine,|maine$|usa|united st'),('France','france'),('Canada other','canada')]:
        if re.search(r,p):return k
    return p
for n in range(4):
    c=collections.Counter(ctry((evs(i,'BIRT') or [['','?']])[0][1]) for i in order if line.get(i)==n);print(n,c.most_common(14))
    e=sorted((yr(i,'BIRT'),clean(nm(i)),g[i]) for i in order if line.get(i)==n and yr(i,'BIRT'))[:3];print(e, max(g[i] for i in order if line.get(i)==n))
print(max(len(p['n']) for p in out),[p['n'] for p in out if len(p['n'])>38][:20])
print([(p['n'],p['f']) for p in out if p['f']])

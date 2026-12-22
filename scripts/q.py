import json,re,collections
d=json.load(open('work/raw.json'));I,F=d['I'],d['F']
nm=lambda i:re.sub(r'\s+',' ',I[i]['names'][0].replace('/',' ')).strip()
def yr(i,t):
    for e in I[i]['ev']:
        if e['t']==t:
            m=re.search(r'\b(\d{3,4})\b(?!.*\b\d{3,4}\b)',e.get('DATE',''))
            if m:return int(m[1])
par={i:[(F[f].get('HUSB'),F[f].get('WIFE')) for f in dict.fromkeys(I[i]['famc']) if f in F] for i in I}
kids=collections.defaultdict(list)
for f in F.values():
    for r in('HUSB','WIFE'):
        if f.get(r):kids[f[r]]+=f['c']
root='@I122648726105@'
gen={root:0};q=[root]
while q:
    i=q.pop(0)
    for a in par[i]:
        for p in a:
            if p in I and p not in gen: gen[p]=gen[i]+1;q.append(p)
print('gens',sorted(collections.Counter(gen.values()).items()))
print('multi famc',[(nm(i),[[nm(x) if x in I else None for x in a] for a in par[i]]) for i in I if len(par[i])>1])
bad=[]
for i in I:
    for a in par[i]:
        for p in a:
            if p in I:
                x,y=yr(p,'BIRT'),yr(i,'BIRT')
                if x and y and (y-x<13 or y-x>75): bad.append((gen.get(i),nm(i),y,'parent',nm(p),x))
                dd=yr(p,'DEAT')
                if dd and y and y>dd+1: bad.append((gen.get(i),nm(i),y,'parent died',nm(p),dd))
print(len(bad));[print(b) for b in sorted(bad,key=lambda b:(b[0] is None,b[0] or 0))[:70]]
non=[i for i in I if i not in gen];print('nonanc',len(non))
def rel(i): return
# siblings of ancestors
s=[i for i in non if any(p in gen for a in par[i] for p in a)]
print('sibs of ancestors',len(s));print([ (nm(i),yr(i,'BIRT'),[gen.get(p) for a in par[i] for p in a if p]) for i in s if min(gen[p] for a in par[i] for p in a if p in gen)<=3])
ns=collections.Counter((nm(i).lower(),yr(i,'BIRT')) for i in I);print('dups',[k for k,v in ns.items() if v>1])
print('Ham/Menzel',[nm(i) for i in I if re.search('menzel|warren|karen',nm(i),re.I)])
print('deep',[(gen[i],nm(i),yr(i,'BIRT')) for i in gen if gen[i]>=max(gen.values())-1])
print('oldest',sorted([(yr(i,'BIRT'),nm(i),gen[i]) for i in gen if yr(i,'BIRT')])[:12])
print('no parent multi-path', sum(1 for i in gen if sum(k in gen for k in kids[i])>1))
print(collections.Counter((e.get('PLAC') or '?').split(',')[-1].strip() for i in gen for e in I[i]['ev'] if e['t']=='BIRT').most_common(60))

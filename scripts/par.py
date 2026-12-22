import json,sys,re
sys.path.insert(0,'scripts');from wt import get,F;from score import P,sim,score
import wt
M=json.load(open('work/match.json'));ids=sorted({str(m[k]) for m in M.values() for k in('Father','Mother') if m.get(k)})
D={}
for a in range(0,len(ids),80):
    j=get(dict(action='getPeople',keys=','.join(ids[a:a+80]),fields=F))
    for k,v in (j[0].get('people') or {}).items(): D[str(k)]=v
json.dump(wt.cache,open(wt.C,'w'));json.dump(D,open('work/parents.json','w'))
W=[1]*len(P)
for i in range(len(P)-1,0,-1):W[P[i]['c']]+=W[i]
K={}
for i,p in enumerate(P):K.setdefault(p['c'],[]).append(i)
ok=[];bad=[];none=[];newp=[]
y=lambda s:str(s or '')[:4]
def lab(m):return f"{m.get('Name')} {m.get('FirstName','?')} {m.get('LastNameAtBirth','?')} {y(m.get('BirthDate'))}-{y(m.get('DeathDate'))}"
for i,m in M.items():
    i=int(i)
    for sx,k in(('M','Father'),('F','Mother')):
        t=next((q for q in K.get(i,[]) if P[q]['s']==sx),None);w=D.get(str(m.get(k)))if m.get(k) else None
        if t is None:
            if w:newp.append((i,k,lab(w)))
            continue
        q=P[t];d=f"[{i}] {P[i]['n'][:34]} ({m['Name']} s{m['s']}) {k}: tree [{t}] {q['n'][:40]} {q['by']}-{q['dy']} w{W[t]}"
        if not w: none.append((W[t],d));continue
        f=sim(q['n'],(w.get('FirstName')or'')+' '+(w.get('MiddleName')or''));l=sim(q['n'],(w.get('LastNameAtBirth')or'')+' '+(w.get('LastNameOther')or''))
        yb=int(y(w.get('BirthDate')) or 0);yd=int(y(w.get('DeathDate')) or 0)
        dd=(bool(q['by'] and yb and abs(q['by']-yb)>12) or bool(q['dy'] and yd and abs(q['dy']-yd)>12))
        (ok if f>.7 and l>.7 and not dd else bad).append((W[t],d+' | WT '+lab(w)))
print('parent links ok',len(ok),'diff',len(bad),'WT blank',len(none),'WT extends',len(newp))
for n,x in(('DIFF',bad),('BLANK',none)):
    print('==',n);[print(a[1]) for a in sorted(x,key=lambda a:-a[0])]
json.dump(dict(ok=[a[1] for a in ok]),open('work/ok.json','w'))

import json,sys
P=json.load(open('work/data.json'))['p']
f=lambda e:' / '.join(', '.join(x) for x in e)[:80]
K={}
for i,p in enumerate(P):K.setdefault(p['c'],[]).append(i)
def w(i,d,m):
    p=P[i];print('  '*d+f"{i} {p['n'][:48]} | {f(p['b'])} | {f(p['d'])}")
    if d<m:
        for k in K.get(i,[]):w(k,d+1,m)
for i,m in((229,4),(260,3),(246,3),(368,3),(450,3),(369,3),(392,2),(459,4),(137,3),(103,2),(167,1),(249,1),(139,1),(188,1),(195,2),(63,1),(188,1)):
    w(i,0,m);print()

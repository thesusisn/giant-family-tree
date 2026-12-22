import json
P=json.load(open('work/data.json'))['p']
W=[1]*len(P)
for i in range(len(P)-1,0,-1): W[P[i]['c']]+=W[i]
def s(i):
    p=P[i];f=lambda e:' / '.join(', '.join(x) for x in e)[:95]
    return f"{i} g{p['g']} L{p['l']} w{W[i]} <-{p['c']} {p['n'][:50]} | b {f(p['b'])} | d {f(p['d'])}"
print('\n'.join(s(i) for i in range(len(P)) if W[i]>=9 or 2<P[i]['g']<=6))

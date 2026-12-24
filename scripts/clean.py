import re,json
def clean(b):
    src=[]
    def ref(m):
        t=wiki(m[1]);u=re.search(r'https?://[^\s\]|<]+',m[1])
        if len(t)>8 and not re.match(r'Ibid',t):src.append([t[:240],u[0] if u else ''])
        return ''
    def wiki(t):
        t=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',t);t=re.sub(r'\[https?://\S+\s+([^\]]*)\]',r'\1',t);t=re.sub(r'\[?https?://[^\s\]]+\]?','',t)
        t=re.sub(r"'{2,}",'',t);t=re.sub(r'<[^>]+>',' ',t);return re.sub(r'\s+',' ',t).strip(' *:;')
    b=re.sub(r'<!--.*?-->','',b,flags=re.S)
    b=re.sub(r'<ref[^>/]*/>','',b);b=re.sub(r'<ref[^>]*>(.*?)</ref>',ref,b,flags=re.S)
    for _ in range(4):b=re.sub(r'\{\{[^{}]*\}\}','',b,flags=re.S)
    b=re.sub(r'\{\|.*?\|\}','',b,flags=re.S);b=re.sub(r'\[\[Category:[^\]]*\]\]|\[\[(Image|File):[^\]]*\]\]','',b,flags=re.I)
    b=re.sub(r'<br ?/?>','\n',b)
    m=re.split(r'\n?==+\s*(?:Sources?|Références|References|Notes|Acknowledg\w*|Remerciements|Research [Nn]otes)[^=\n]*==+',b,maxsplit=1)
    if len(m)>1:
        for l in re.findall(r'^\*+(.*)$',m[1].split('=== Ack')[0],flags=re.M):ref([None,l])
    body=re.sub(r'==+\s*(Biograph\w*|Biografie)\s*==+','',m[0]);body=re.sub(r'^=+\s*(.*?)\s*=+\s*$',r'',body,flags=re.M)
    ps=[wiki(x) for x in re.split(r'\n\s*\n|\n(?=[*#:])',body)]
    ps=[p for p in ps if len(p)>25 and not re.match(r'(This page|WikiTree profile|Cette page|FamilySearch|Thank|Merci|Profile|See )',p)]
    seen=set();s2=[]
    for t,u in src:
        if t[:50] not in seen:seen.add(t[:50]);s2.append([t,u])
    return ps,s2
if __name__=='__main__':
    B=json.load(open('bios.json'));P=json.load(open('data3.json'))['p'];G={}
    for p in P:
        if p.get('wt') and p['st'] in 'vw':
            v=B.get(p['wt'].replace(' ','_'))
            if v:
                ps,s=clean(v['bio']);o=[];n=0
                for x in ps:
                    if n+len(x)>1300:
                        if n<200:
                            c=x[:1200];o.append(c[:c.rfind('. ')+1] or c+'…')
                        break
                    o.append(x);n+=len(x)
                G[p['wt'].replace(' ','_')]=[o,s[:8]]
    json.dump(G,open('text.json','w'),ensure_ascii=False)
    print(len(G),sum(bool(v[0]) for v in G.values()),sum(bool(v[1]) for v in G.values()),sum(len(json.dumps(v,ensure_ascii=False)) for v in G.values())//1000,'KB')

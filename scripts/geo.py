import json,re,unicodedata,collections
P=json.load(open('data3.json'))['p'];FR=json.load(open('../geo/fr.json'))['features'];C=json.load(open('../geo/cities.json'))
def nz(s):
    s=unicodedata.normalize('NFD',s.lower().replace('œ','oe')).encode('ascii','ignore').decode()
    s=re.sub(r"\bste?\b\.?",lambda m:'sainte' if 'e' in m[0] else 'saint',s);return re.sub(r'\s+',' ',re.sub(r"[^a-z0-9]",' ',s)).strip()
def cen(g):
    p=g['coordinates'][0] if g['type']=='Polygon' else max((q[0] for q in g['coordinates']),key=len)
    return round(sum(a[1] for a in p)/len(p),3),round(sum(a[0] for a in p)/len(p),3)
fr=collections.defaultdict(list)
for f in FR:
    n=nz(f['properties']['nom']);fr[n].append((f['properties']['code'][:2],cen(f['geometry'])))
city=collections.defaultdict(list)
for n,c,a,la,lo,pop in C:city[(c,nz(n))].append((pop,a,la,lo))
REG={'normandie':'76 27 14 50 61','perche':'61 28 72 41','poitou':'86 79 85','aunis':'17','saintonge':'17 16','ile de france':'75 77 78 91 92 93 94 95 28 60','picardie':'80 02 60','bretagne':'35 22 29 56 44','anjou':'49 53','maine':'72 53 61','angoumois':'16','champagne':'51 08 10 52','orleanais':'45 41 28','touraine':'37','brie':'77','beauce':'28','guyenne':'33 24 47','gascogne':'33 32 40','bourgogne':'21 71 89 58','berry':'18 36','artois':'62','flandre':'59','limousin':'87 19 23','auvergne':'63 15','languedoc':'31 34 30 11','lorraine':'54 55 57 88','dauphine':'38 26','provence':'13 83 84','lyonnais':'69','loire atlantique':'44','ille et vilaine':'35','maine et loire':'49','eure et loir':'28','charente maritime':'17','seine maritime':'76','calvados':'14','orne':'61','sarthe':'72','vendee':'85','vienne':'86','deux sevres':'79','loiret':'45','cher':'18','eure':'27','nord':'59','manche':'50','oise':'60','somme':'80','aisne':'02','charente':'16','gironde':'33','saosnois':'72','mantois':'78'}
H=json.load(open('hand.json'))
def country(z):
    if re.search(r'nouvelle france|new france|quebec|bas canada|lower canada|canada est|canada east|acadi|nova scotia|new brunswick|nouveau brunswick|canada',z):return 'CA'
    if re.search(r'australi|new south wales|nsw',z):return 'AU'
    if re.search(r'england|united kingdom|angleterre|wales\b|scotland|sussex|cambridgeshire|kent$',z):return 'GB'
    if re.search(r'ireland',z):return 'IE'
    if re.search(r'netherl|nederland|holland|pays bas|zeeland|friesland',z):return 'NL'
    if re.search(r'belgi|flandre|vlaanderen',z):return 'BE'
    if re.search(r'denmark|danemark|danmark',z):return 'DK'
    if re.search(r'russia|ukrain|molots|chort|taurida|borozenko',z):return 'UA'
    if re.search(r'prussia|poland|polen|danzig|westpreu|elbing|marienburg',z) :return 'PL'
    if re.search(r'german|allemagne|deutschland',z):return 'DE'
    if re.search(r'suisse|switzerland|geneve',z):return 'CH'
    if re.search(r'france|perche|poitou|normandie|bretagne',z) and 'nouvelle' not in z:return 'FR'
    if re.search(r'usa|united states|etats unis|, maine|maine$|california|new york|massachusetts',z):return 'US'
def loc(pl):
    r=loc0(pl)
    if r:return r
    z=nz(pl)
    for k,v in H['reg'].items():
        if re.fullmatch('('+k+')( (france|canada|nouvelle|colony|of|nova|scotia|england|kingdom|united))*',z):return tuple(v)
def loc0(pl):
    parts=[q for q in(nz(x) for x in re.split(r'[,()\[\]]| - ',pl)) if q];z=nz(pl)
    if not parts:return
    for k,(la,lo,nm) in H['re'].items():
        if re.search(k,z) and not(country(z)=='FR' and lo<-20) and not(country(z) in('CA','US') and -6<lo<60) and not(nm=='Saint-Malo' and 'jersey' in z):return la,lo,nm
    c=country(z);S={'CA','US','GB'}
    if c=='FR':
        dep=set()
        for q in parts[1:]:
            for r,ds in REG.items():
                if r in q:dep|=set(ds.split());
            if dep:break
        for i,q in enumerate(parts[:2 if len(parts)<4 else 3]):
            q2=[q]+([re.sub(r'^(notre dame|saint [a-z]+|sainte [a-z]+) (de|d|du) ','',q)] if ' ' in q else [])
            for n in q2:
                h=[x for x in fr.get(n,[]) if not dep or x[0] in dep]
                if len(h)==1 or (h and dep):return *h[0][1],None
                k=[x for x in city.get(('FR',n),[])];
                if k and not dep:
                    b=max(k);return b[2],b[3],None
            if i==0 and dep and any(n.startswith(q+' ') for n in ()):pass
        # commune merged or longer name: prefix match inside region
        if dep and len(parts[0])>5:
            h=[(n,x) for n,l in fr.items() if n.startswith(parts[0]) for x in l if x[0] in dep]
            if len(h)==1:return *h[0][1][1],None
        return
    if c:
        AD={'quebec':'10','new brunswick':'04','nova scotia':'07','maine':'ME','new york':'NY','massachusetts':'MA','california':'CA'}
        want=next((v for k,v in AD.items() if k in z),'10' if c=='CA' else None)
        for q in parts[:3]:
            if q in('canada','quebec','france','england','maine','germany','netherlands','prussia','new brunswick') and q!=parts[0]:continue
            h=city.get((c,q)) or []
            if want:h=[x for x in h if x[1]==want] 
            if h:b=max(h);return b[2],b[3],None
L={};miss=collections.Counter();tot=0
for p in P:
    for k in'bdu':
        for e in p[k]:
            pl=e[1]
            if not pl:continue
            tot+=1
            if pl not in L:L[pl]=loc(pl)
            if not L[pl]:miss[pl]+=1
json.dump({k:v for k,v in L.items() if v},open('loc.json','w'),ensure_ascii=False)
print('events',tot,'missing',sum(miss.values()),'distinct',len(miss));print([f'{a}×{b}' for a,b in miss.most_common(230)])

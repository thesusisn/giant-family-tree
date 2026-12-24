import json,re,collections
R=json.load(open('photos.json'));u={}
for k,v in R.items():
    for x in v:u.setdefault(x['ImageName'],dict(x,who=[]))['who'].append(k)
K=[('Marriage',r'mariage|marriage|wedding|noces|\bmarr'),('Baptism',r'bapt|naissance|birth'),('Burial',r'burial|s[ée]pulture|inhum|d[ée]c[èe]s|death|enterrement'),('Census',r'recens|census'),('Notary act',r'contrat|contract|notari|inventaire|inventory|testament|concession|vente|\bbail|will\b|oath|serment|confirmation|abjuration|engagement'),('Signature',r'signature'),('Map',r'\bcarte\b|\bmap\b|\bplan\b'),('Book page',r'tanguay')]
bad=r'blason|armoiries|coat|\barms\b|crest|memorial|plaque|monument|tomb|grave|statue|painting|timbre|stamp|sticker|flag|obit'
S=[]
for x in u.values():
    t=x['Title'] or '';w,h=int(x['Width']or 0),int(x['Height']or 0)
    if x['ImageName'].endswith('.pdf') or w<220 or min(w,h)<50 or re.search(bad,t,re.I):continue
    k=next((n for n,r in K if re.search(r,t,re.I)),None)
    if not k and x['Type']=='source':k='Record'
    if not k:continue
    if x['Date'] and x['Date'][:4]>'1925':
        x['Date']='0000-00-00'
    x['kind']=k;S.append(x)
json.dump(S,open('sel.json','w'),ensure_ascii=False);print(len(S),collections.Counter(x['kind'] for x in S))

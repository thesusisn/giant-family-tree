import json,re
d=json.load(open('work/data.json'));P=d['p'];M=json.load(open('work/match.json'));ok=json.load(open('work/ok.json'))['ok']
link={}
for s in ok:
    a=re.match(r'\[(\d+)\] .*?\((\S+) s([\d.]+)\) \w+: tree \[(\d+)\].*\| WT (\S+)',s)
    link.setdefault(int(a[1]),[]).append((int(a[4]),a[5]))
conf={}
for i,m in M.items():
    i=int(i)
    if P[i]['g']>2 and (m['s']>=7.4 or link.get(i)): conf[i]=m['Name']
for i,l in link.items():
    if i in conf:
        for t,n in l: conf.setdefault(t,n)
D={ # first wrong/unsupported person -> reason (everyone above inherits it)
334:"Doubtful link. Jacob Siemens was a Mennonite born near Danzig in 1740. These parents are a Palatine family in Rhinebeck, New York. WikiTree lists no parents for him.",
335:"Doubtful link. Jacob Siemens was a Mennonite born near Danzig in 1740. These parents are a Palatine family in Rhinebeck, New York. WikiTree lists no parents for him.",
260:"Doubtful link. Sir Robert Abdy, 3rd Baronet, did have a daughter Jane, but The Peerage says she died young. No source found makes her the mother of Susannah Cook of Little Faringdon.",
213:"Doubtful link. A woman from Mery-sur-Cher in central France is given as the mother of a Mennonite born near Danzig. No source found supports it.",
318:"Doubtful link. Catharina Tiessen lived in the Vistula Delta. This man lived and died in Glehn in the Rhineland and has a different surname.",
574:"Doubtful link. He would have been about 17 when Barbe Viot was born. WikiTree lists no parents for her.",
575:"Doubtful link. A man's name, Guillaume, is entered as Barbe Viot's mother. WikiTree lists no parents for her.",
523:"Doubtful link. WikiTree lists no parents for Nicolas Després.",
524:"Doubtful link. WikiTree lists no parents for Nicolas Després, and these dates would make her 102.",
528:"Wrong parent. WikiTree gives Marie Dugas's parents as Abraham Dugas (1616 to 1700) and Marguerite Doucet. This entry is a Doucet.",
205:"Wrong parent. WikiTree gives Marie Anne's mother as Marie Anne Ouellet (1760 to 1834).",
566:"Wrong parent. He is entered as born after his own son. WikiTree gives André's father as Guillaume Couillard (about 1525 to 1568).",
306:"Probably the wrong father. WikiTree gives Marie Claire's father as Pierre Jacques Dessaint dit St-Pierre (1745 to 1828)."}
N={67:"WikiTree gives his birth as 7 June 1795 in L'Islet. The 1775 date in your tree would make him 101.",
49:"WikiTree gives his birth as 31 January 1848 in Frenchville, not 30 June.",
452:"WikiTree gives his death as 23 October 1651, not 1652.",
469:"The death date here is copied from his son Romain. WikiTree gives about 1683.",
208:"No source found for this link. WikiTree lists no parents for Martin Hamm (1740 to 1806).",
230:"No source found for this link. WikiTree and Find a Grave leave Peter Siemens's mother blank.",
246:"No source found for this link. WikiTree lists no parents for Anna Dyck, so the Rotterdam and Danish families above are unproven.",
245:"Marienburg here is almost certainly the West Prussian town (now Malbork), not the one near Hildesheim. WikiTree lists no parents for Anna Dyck.",
149:"First district mayor (Oberschulze) of the Chortitza Colony. WikiTree and Find a Grave give his birthplace as Gross Brunau near Danzig, not Hildesheim, and his birth as 16 April 1765.",
18:"Kleefeld here is probably the Molotschna village where her father died, not the one in Hannover.",
86:"The Hesse birthplace looks like a place-name mix-up. His father is recorded in West Prussia, then Chortitza.",
139:"Supported by the published genealogy of Johann Cornies (1789 to 1848), the Mennonite reformer, which lists him as Johann's father.",
140:"Supported by the published genealogy of Johann Cornies, which lists Maria Klassen (1760 to 1833) as Johann's mother.",
89:"The published Cornies genealogy lists a Heinrich Cornies born 1806 as a brother of Johann Cornies, the Mennonite reformer.",
450:"Supported by the Dictionary of Canadian Biography: baptised 11 October 1588 at Saint-Servan, son of André Couillart and Janne Basset. Son-in-law of Louis Hébert.",
160:"Convict records agree: born 1790 at Henfield, Sussex, tried at the Sussex Assizes, arrived at Port Jackson in April 1806. Your tree says Etchingham.",
159:"Sources disagree. One gives his birth as about 1772 in Wales, not 1780 in Birmingham.",
103:"His birth at Parramatta on 17 March 1809 is confirmed by a family history. Another source gives his death as 1892, not 1884.",
351:"Check this one. Mary Bowlden's father is entered with her husband's surname, Geere.",
12:"Deprey looks like her married name. Her father is a Theriault.",
42:"Depré looks like her married name. Her father is a Dube.",
50:"Jendreau looks like her married name. Her father is a Thibodeau.",
569:"WikiTree gives Jehanne Basset's mother as Perrine Hodié (born about 1535)."}
SUP={139,140,450,160,103}
below={}
for i,p in enumerate(P):
    below[i]=i if i in D else below.get(p['c'])
    p['st']='x' if below[i] is not None else 'v' if i in conf or i in SUP else ''
    f=[]
    if i in D:f.append(D[i])
    elif below[i] is not None:f.append(f"This branch hangs on a doubtful link at {P[below[i]]['n']}.")
    if i in N:f.append(N[i])
    if p['by'] and p['dy'] and p['dy']-p['by']>100 and i not in(67,469,524):f.append(f"The dates make this person {p['dy']-p['by']}, so one is probably wrong.")
    p['fc']=f
    if i in conf and i not in D:p['wt']=conf[i]
    p['r']=1 if i in D else 0
d['s']={k:sum(p['st']==k for p in P if p['g']) for k in('v','x','')}
d['bad']=[i for i in D if below.get(P[i]['c']) is None]
json.dump(d,open('work/data2.json','w'),ensure_ascii=False,separators=(',',':'))
print(d['s'],[(i,P[i]['n'],P[i]['c'],sum(below[j]==i for j in below)) for i in D])
by={}
for p in P:
    if p['l']>=0:by.setdefault(p['l'],[]).append(p['st'])
print({l:(s.count('v'),s.count('x'),s.count('')) for l,s in by.items()})
print('max g not doubtful',max((p['g'],p['n']) for p in P if p['st']!='x'),'max v',max((p['g'],p['n']) for p in P if p['st']=='v'))

"""Second fact check (December 2026): corrections from records, WikiTree and published family histories. Reads work/data3.before.json, writes work/data3.json. Public facts only."""
import json,collections
d=json.load(open('work/data3.before.json'));P=d['p']
kids=lambda i:[j for j,q in enumerate(P) if q['c']==i]
def yr(e):
    import re
    y=re.findall(r'\b(1[0-9]{3})\b',e[0][0]) if e else [];return int(y[0]) if y else None
def ed(i,note=None,**k):
    p=P[i];p.update(k)
    if 'b' in k:p['by']=yr(k['b'])
    if 'd' in k:p['dy']=yr(k['d'])
    if 'by' in k or 'dy' in k:p.update({x:k[x] for x in('by','dy') if x in k})
    if note:p['fc']=[note] if k.get('fc') is None else k['fc']
def add(i,note):P[i]['fc']=[x for x in P[i]['fc'] if x!=note]+[note]
def ok(i,wt):P[i].update(wt=wt,st='v')
bad=[]
def doubt(i,note):
    bad.append(i);P[i].update(st='x',fc=[note]);P[i].pop('wt',None)
    todo=kids(i)
    while todo:
        j=todo.pop();P[j].update(st='x',fc=[f"This branch hangs on a doubtful link at {P[i]['n']}."]);todo+=kids(j)
# newly matched on name, dates and family
for i,w in {63:'Young-43459',64:'Davis-82355',103:'Davis-8848',116:'Hudon-565',117:'Lapointe-1929',123:'Michaud-1065',159:'Davis-17306',166:'Cook-37219',178:'Hudon-104',179:'Lévesque-518',286:'Michaud-88',308:'Soucy-80',375:'Dalleray-6',466:'Dugas-9',473:'Brun-2',529:'Raymond-422',643:'Geere-76',567:'Boullain-1'}.items():ok(i,w)
add(529,'The matching WikiTree profile gives no source.')
# --- Australia
add(63,'Birthplace: no record found shows where he was born. WikiTree repeats New South Wales without a source. A directory lists a Thomas Young, dairyman, in Underwood Street, Paddington, in 1857–58. His widow’s last address was in the same street, so it may be him.')
add(64,'WikiTree calls her Ann Davis, with the same birthday and parents, but says she died at Wallsend in 1890. Your tree says Paddington, 1902. Only a death certificate can settle it.')
ed(103,d=[['7 Jun 1880','Chambers Street, Glebe, NSW, Australia']])
P[103]['fc']=['Death corrected from 1884 to 1880. His funeral notice ran in the Sydney Morning Herald on 9 June 1880, from his home in Chambers Street, Glebe, to Enfield Cemetery.','Born at Parramatta on 17 March 1809 and baptised there on Christmas Day 1812 by Samuel Marsden.']
P[104]['fc']=['She married James Davis at St Philip’s, Sydney, in 1831. Sources give her surname as Fowles or Faulkner. Her funeral notice was in the Sydney Morning Herald on 21 June 1869.']
ed(159,d=[]);P[159]['fc']=['Convicted at Hereford in March 1797 of breaking into a shop at Ross and sentenced to death, then to transportation. He came on the Royal Admiral in November 1800. The Hereford Journal reported both the arrest and the sentence.','Birth: his trial papers call him a native of Birmingham. The baptism of 10 September 1780, son of William and Ruth, is the best match found, not proof.','Death: your tree said 1868 and WikiTree says 1852. Family researchers have not found a certain record, so the date is left blank.']
for i in(247,248):add(i,'Possible parents only. They come from a Birmingham baptism of 1780 that fits William’s age, but nothing ties that child to the convict.')
P[160]['fc']=['Tried on 28 July 1804 in Sussex for housebreaking at Etchingham and sentenced to hang, then to transportation. She came on the William Pitt in April 1806.','Birth: baptised at Henfield on 18 April 1790 if she is Edward and Mary Geere’s daughter. That would make her 14 at her trial. Other papers say 15 or 17.']
P[160]['b']=[['18 Apr 1790','Henfield, Sussex, England']]
for i in(249,250):add(i,'Probable parents, not proven. The researchers who have worked on Mary Geer longest rate this Henfield family as about a 50% chance.')
add(250,'Baptised at Henfield on 25 October 1761, daughter of Robert and Mary Bowlden.');ed(250,b=[['25 Oct 1761','Henfield, Sussex, England']])
add(349,'Not proven to be Edward’s father. The baptism found for his son Edward was at Hellingly in 1753, about 10 years before the Edward who lived at Henfield.')
doubt(350,'Doubtful link. Joseph Geer married Jane Bennet at Wartling in 1752, but WikiTree gives Edward’s mother as Mary Patchin. The Bennetts entered behind her lived in Montgomeryshire, Wales, with nothing to connect them to Sussex.')
doubt(351,'Wrong father. Mary Bowlden’s baptism at Henfield on 25 October 1761 names her parents as Robert and Mary Bowlden.')
doubt(352,'Wrong mother. Mary Bowlden’s baptism at Henfield on 25 October 1761 names her parents as Robert and Mary Bowlden.')
P[163]['fc']=['John Lees of Winson married Mary Lovesy at Hampnett on 5 May 1781, as the parish register transcript shows. His parents are not proven.']
P[253]['fc']=['A tomb to Neddy Lees, died 1782, still stands in Winson churchyard and is a listed monument. The birth at Ashton-under-Lyne, about 200 km away, has no source.']
P[254]['fc']=['Her birth year must be wrong. Born in 1738, she would have been 11 when her son was born.']
for i in(355,356):doubt(i,'Doubtful link. These Lees lived at Ashton-under-Lyne in Lancashire. No source found connects them to the Lees of Winson in Gloucestershire.')
P[166]['fc']=['Buried at Lechlade in November 1833, aged 82. WikiTree lists no parents for her.']
for i in(257,258):add(i,'No source found for this link. WikiTree lists no parents for William Godwin of Little Faringdon.')
for i in(264,265):doubt(i,'Doubtful link. This couple belonged to Shropshire. No source found connects them to William Poole of Lyme Regis, on the Dorset coast.')
add(170,'Her parents were at Axminster, 8 km from Lyme Regis, so the Wiltshire birthplace is probably wrong.')
add(65,'He married Catharine Stevens at Willoughby, New South Wales, on 2 November 1853, according to published trees.')
doubt(513,'Doubtful link. A Yorkshire man who died aboard HMS Boyne in 1710 is given as the father of a Cambridgeshire villager.')
if P[514]['st']!='x':doubt(514,'Doubtful link. She lived and died at Tollerton in Yorkshire. Nothing connects her to Downham in Cambridgeshire.')
for i in(653,654):doubt(i,'Doubtful link. A Scottish couple is given as the parents of a man from Littleport in Cambridgeshire. The surnames only sound alike.')
for i in(601,602):add(i,'No source found. They are recorded in Wiltshire, about 100 km from their daughter’s home at Portslade.')
# Geer and Mascall
P[429]['b']=[['30 Dec 1695','Heathfield, Sussex, England']];P[429]['by']=1695
ed(503,n='Joseph Mascall',b=[['1 Jun 1662','Heathfield, Sussex, England']],d=[],wt='Mascall-53',st='v');P[503]['fc']=['Corrected. Your tree had his brother Thomas here. Mary Mascall was baptised in 1695 as the daughter of Joseph Mascall and Mary Fuller.']
ed(504,n='Mary Fuller',b=[['abt 1670','Heathfield, Sussex, England']],d=[],wt='Fuller-8470',st='v');P[504]['fc']=['Corrected from “Mary Ann Mascall”. Joseph Mascall married Mary Fuller of Maresfield at Heathfield on 24 February 1691. The 1749 death in your tree belongs to her daughter.']
ed(551,n='Elizabeth Banister',wt='Banister-477',st='v');P[551]['a']=['Elisabeth Geere'];P[551]['fc']=['Geere was her married name. She married Thomas Geere at Fletching on 6 December 1663.']
# --- Hamm
S=P[86]['sib'];sk={}
for n,b,x in S:
    if 'Martin' in n.split()[0]:continue
    sk.setdefault((n.split()[0][:4],b),[n,b,x])
ed(86,n='Martin Martin Hamm',b=[['1 Jul 1782','Lakendorf, Gross Werder, Prussia']],d=[['bef 1850','Einlage, Chortitza, South Russia']],sib=[['Christian Martin Hamm',1780,1855]]+list(sk.values()))
P[86]['fc']=['Corrected. Your tree had his brother Christian here. Published Mennonite trees give the 1824 Martin’s parents as Martin Martin Hamm and Helena Enns, who married on 1 March 1804.','His birth year varies between sources, from 1782 to 1787, and one gives his death as 1882.']
ed(53,n='Martin Martin Hamm',sib=[['Abram Martin Hamm',1812,1871]]);P[53]['a']=['Martin Christian Hamm']
P[53]['fc']=['The middle name was changed with the father. Mennonites used the father’s first name, so a son of Martin is Martin Martin.']
doubt(87,'Wrong mother. Aganetha Doerksen was the wife of Christian Hamm, the brother of this Martin.')
P[88]['fc']=['She married Martin Hamm on 1 March 1804. Trees disagree on her birthplace: Krebsfelde in Prussia or Neuendorf in Chortitza.']
P[137]['b']=[['Feb 1740','Lakendorf, Gross Werder, Prussia'],P[137]['b'][1]]
P[18]['b']=[['28 Dec 1872','Kleefeld, Molotschna, South Russia']];P[18]['fc']=['Birthplace corrected. Your tree had the Kleefeld in Hannover, but her family lived in the Molotschna village of that name.']
doubt(98,'Doubtful link. This woman was born at Poggensee and died at Nusse, both in Holstein. Isaac Sawatzky’s family were Mennonites from Elbing who moved to Molotschna.')
for i in(216,217):doubt(i,'Doubtful link. A family from Noord-Brabant in the Netherlands is given as the parents of a Mennonite who died in Molotschna. No source found supports it.')
add(141,'The Dutch birthplace is probably wrong and seems to come from the family attached behind him.')
for i in(235,236):doubt(i,'Doubtful link. No source found. Mechtildis Janssen was baptised, married and buried at Gemert in Brabant, far from the Mennonites of Danzig.')
for i in(344,345):doubt(i,'Doubtful link. This family belonged to Esslingen in south Germany. Nothing connects them to the Mennonite Dycks near Marienburg.')
for i in(346,347):doubt(i,'Doubtful link. This couple lived at Rotterdam. WikiTree lists no parents for Anna Dyck, two generations below, and no source connects them.')
P[149]['b']=[['7 Apr 1765','Gross Brunau, , Danzig, Germany']]
ed(243,n='Gerhard Doerksen',b=[['abt 1720','Prussia']],d=[],wt='Doerksen-389',st='v');P[243]['fc']=['Corrected. Your tree mixed him up with another Gerhard Doerksen (born 1719), who married Loysa Dorothea Thamm. This one married Sara Klassen about 1741.']
for i in(340,341):doubt(i,'Wrong parents. They belong to the other Gerhard Doerksen, born in 1719. That also removes the French Gilles family behind them.')
ed(244,b=[['abt 1720','Danzig, Prussia']],d=[['abt 1751','']],wt='Klassen-41',st='v');P[244]['fc']=['Death corrected from 1820, which would have made her 100.']
ed(343,n='Cornelia de Braal',d=[['1734','']],wt='De_Braal-1',st='v');P[343]['fc']=['Your tree had Elisabeth Eemsen, with this woman’s baptism (9 October 1689, Schoondijke). WikiTree gives Sara’s mother as Cornelia de Braal.']
# --- French Canada
for i in(133,134):
    todo=[i];P[i]['c']='Ouellet-1548'
    while todo:
        j=todo.pop();P[j]['g']+=1;todo+=kids(j)
P[133]['fc']=['Moved back one generation. He was Théodore’s grandfather. The parish registers show a son, also Alexandre, born in 1808 and married in 1828.']
P[134].update(wt='Laplante-414',d=[['6 May 1875','']],dy=1875);P[134]['fc']=['Moved back one generation. The 1887 death in your tree belongs to another woman of the same name, who married Jean-Baptiste Lavoie in 1816.']
ed(84,b=[['23 Feb 1834','St Basile N-B Canada']]);P[84]['fc']=['Parents corrected: Alexandre Ouellet (born 1808) and Priscille Choret. Your tree skipped them and went straight to his grandparents.']
ed(309,n='Marie Brigitte St-Pierre',b=[['1729','']],d=[['1808','']],wt='St-Pierre-22',st='v');P[309]['a']=[];P[309]['fc']=['Corrected. Your tree had her sister or cousin Marie-Anne St-Pierre, who was married to a Bois and having his children in the same years.']
ed(287,b=[['1714','Chateau Richer, Quebec, Canada']]);P[287]['fc']=['Birth corrected from 1704 to about 1714. Born in 1704, she would have been 57 when her son was born.']
ed(567,b=[['abt 1530','Bretagne, France']]);ed(519,b=[['abt 1560','Saint-Malo, Ille-et-Vilaine, Bretagne, France']]);P[519]['fc']=['Birth corrected. His parents’ banns were read about 1551 and his brother Pierre was born in 1554, so 1552 does not fit.']
for i in(580,581):doubt(i,'Doubtful link. A couple from Brittany and Champagne is given as the parents of a woman from Aniane, near the Mediterranean.')
# ages that cannot be right
for i,p in enumerate(P):
    if isinstance(p['c'],int) and p['c']>0 and p['st']!='x' and p['by'] and P[p['c']]['by']:
        a=P[p['c']]['by']-p['by']
        if a<13 and i!=254:add(i,f"The dates make {'her' if p['s']=='F' else 'him'} {a} when this child was born, so one of them is wrong.")
d['bad']=[i for i in d['bad'] if P[i]['st']=='x']+[i for i in bad if not any(P[j]['st']=='x' for j in [P[i]['c']] if isinstance(j,int))]
d['bad']=list(dict.fromkeys(d['bad']));d['s']=dict(collections.Counter(p['st'] for p in P if p['g']))
json.dump(d,open('work/data3.json','w'),ensure_ascii=False,separators=(',',':'));print(d['s'],len(d['bad']),[P[i]['n'] for i in d['bad']])

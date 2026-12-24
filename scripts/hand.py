import json
T='''riviere ouelle|bouteillerie|47.436|-70.018|Rivière-Ouelle
riviere du loup|47.835|-69.536|Rivière-du-Loup
andre.*kamouraska|andre de kamour|47.673|-69.728|Saint-André-de-Kamouraska
pocatiere|grande anse|47.366|-70.033|La Pocatière
roch des aulnai|47.309|-70.176|Saint-Roch-des-Aulnaies
jean port jol|trois saumons|47.214|-70.272|Saint-Jean-Port-Joli
cap st ignace|cap saint? ?ignace|cap saint ignace|47.036|-70.459|Cap-Saint-Ignace
islet|47.128|-70.375|L'Islet
isle aux grues|ile aux grues|47.065|-70.550|Isle-aux-Grues
kamouraska|47.567|-69.867|Kamouraska
famille.*orleans|46.973|-70.956|Sainte-Famille
francois.*orleans|47.005|-70.813|Saint-François (Île d'Orléans)
laurent.*orleans|46.862|-71.010|Saint-Laurent (Île d'Orléans)
jean.*orleans|46.918|-70.897|Saint-Jean (Île d'Orléans)
pierre.*orleans|46.886|-71.071|Saint-Pierre (Île d'Orléans)
(ile|isle) d orleans.*(canada|nouvelle|quebec)|46.920|-70.970|Île d'Orléans
anne de beaupre|petit cap|47.024|-70.928|Sainte-Anne-de-Beaupré
chateau richer|46.967|-71.017|Château-Richer
ange gardien.*(canada|quebec)|46.916|-71.095|L'Ange-Gardien
beauport.*(canada|quebec|france)|46.862|-71.190|Beauport
charlesbourg|bourg royal|46.863|-71.270|Charlesbourg
sillery|46.771|-71.253|Sillery
sainte foy|46.784|-71.287|Sainte-Foy
(levy|lauzon|levis).*(canada|quebec)|46.803|-71.178|Lévis
vallier.*(canada|quebec)|46.888|-70.817|Saint-Vallier
beaumont.*(canada|quebec)|46.833|-71.013|Beaumont
michel.*(bellechasse|durantaye)|46.874|-70.913|Saint-Michel-de-Bellechasse
charles.*bellechasse|46.768|-70.944|Saint-Charles-de-Bellechasse
berthier.*(canada|quebec)|bellechasse|46.921|-70.738|Berthier-sur-Mer
pierre.*riviere du sud|46.916|-70.641|Saint-Pierre-de-la-Rivière-du-Sud
francois.*riviere du sud|46.890|-70.590|Saint-François-de-la-Rivière-du-Sud
montmagny|pointe a la caille|46.980|-70.555|Montmagny
neuville|pointe aux trembles.*(portneuf|quebec)|46.704|-71.582|Neuville
batiscan|46.504|-72.248|Batiscan
champlain.*(canada|quebec)|46.440|-72.345|Champlain
anne de la perade|46.576|-72.204|Sainte-Anne-de-la-Pérade
trois rivieres|46.345|-72.543|Trois-Rivières
trois pistoles|48.121|-69.180|Trois-Pistoles
isle verte|48.019|-69.342|L'Isle-Verte
tadoussac|48.146|-69.717|Tadoussac
baie saint paul|47.441|-70.505|Baie-Saint-Paul
malbaie|47.654|-70.152|La Malbaie
rimouski|48.449|-68.524|Rimouski
saint simon.*(quebec|canada)|48.204|-69.047|Saint-Simon
saint augustin.*(canada|quebec)|46.740|-71.460|Saint-Augustin
hotel dieu.*quebec|(notre dame|ville|cite) ?(de)? quebec|^quebec( quebec)? (canada )?nouvelle france|^quebec quebec|^quebec (city|canada nouv)|46.813|-71.208|Québec
pointe aux trembles.*montreal|45.640|-73.500|Pointe-aux-Trembles
montreal|ville marie|45.505|-73.555|Montréal
saint francois du lac|yamaska|46.070|-72.835|Saint-François-du-Lac
montmorency|46.880|-71.150|Montmorency
annapolis|port ?royal|pre rond|granville|44.742|-65.515|Port-Royal
grand ?pre|les mines|minas|pisiquit|riviere aux canards|45.108|-64.309|Grand-Pré
beaubassin|chignecto|chipoudy|45.850|-64.260|Beaubassin
pobomcoup|cap sable|43.600|-65.760|Cap-Sable
saint basile|47.356|-68.232|Saint-Basile
saint francois.*madawaska|47.185|-68.900|Saint-François-de-Madawaska
edmundston|47.373|-68.325|Edmundston
sainte anne.*(pays bas|fredericton|new brunswick|nouveau brunswick)|fredericton|ekoupag|45.963|-66.643|Fredericton
van buren|47.157|-67.935|Van Buren
frenchville|sainte luce|47.281|-68.380|Frenchville
fort kent|47.259|-68.589|Fort Kent
wallagrass|47.150|-68.590|Wallagrass
saint francis|47.175|-68.900|St. Francis
saint agatha|sainte agathe.*maine|47.243|-68.317|St. Agatha
eagle lake|47.040|-68.590|Eagle Lake
new canada|47.100|-68.500|New Canada
madawaska|47.355|-68.332|Madawaska
creston|49.095|-116.513|Creston
tofield|53.371|-112.667|Tofield
(neuendorf|schoenhorst|schonhorst|schonenhorst|rosental|rosenthal|einlage|kronsweide|burwalde|osterwick|neuhorst|insel|nieder chortitz|chortitz).*|47.850|35.080|Chortitza colony
felsenbach|borozenko|borosenko|47.630|34.200|Borozenko colony
molots|ohrloff|orloff|tiege|landskrone|schoenau|schonau.*russia|halbstadt|taurida|47.080|35.650|Molotschna colony
sagradowka|zagradovka|47.350|33.000|Sagradowka
danzig|gdansk|schidlitz|nassenhuben|neunhuben|praust|54.330|18.640|Danzig
elbing|ellerwald|elblag|54.160|19.400|Elbing
tiegenhof|tiegenhagen|54.274|19.118|Tiegenhof
hildesheim|marienburg|heubuden|malbork|54.036|19.027|Marienburg
vistula|werder|weichsel|lakendorf|hinterfeld|neuteich|rosenort|54.130|18.990|Vistula Delta
west preu|west pruss|westpreu|54.000|18.900|West Prussia
downham.*(cambr|ely)|52.430|0.233|Little Downham
littleport|52.457|0.306|Littleport
coveney|52.412|0.185|Coveney
^ely|isle of ely|52.399|0.262|Ely
heathfield|50.968|0.255|Heathfield
ovingdean|50.815|-0.077|Ovingdean
wivelsfield|50.973|-0.090|Wivelsfield
henfield|50.931|-0.273|Henfield
etchingham|51.007|0.440|Etchingham
maresfield|51.004|0.090|Maresfield
cuckfield|51.006|-0.143|Cuckfield
winson|51.763|-1.855|Winson
hampnett|51.834|-1.858|Hampnett
faringdon|51.703|-1.680|Little Faringdon
hanningfield|51.667|0.500|West Hanningfield
roxwell|skreens|51.750|0.385|Roxwell
hinderclay|52.354|0.975|Hinderclay
bradfield|52.195|0.791|Bradfield St George
^alne|54.080|-1.241|Alne
tollerton|54.064|-1.216|Tollerton
sywell|52.300|-0.795|Sywell
winterbourne|51.110|-1.760|Winterbourne Earls
parramatta|-33.815|151.003|Parramatta
paddington.*(wales|austral)|sydney|port jackson|-33.868|151.209|Sydney
la rochelle|46.160|-1.151|La Rochelle
brouage|hiers|45.868|-1.075|Brouage
la ventrouze|48.617|0.695|La Ventrouze
copechagniere|46.850|-1.350|La Copechagnière
crouzille|46.120|2.730|La Crouzille
liguaire|46.327|-0.500|Saint-Liguaire
soulle|46.183|-1.017|Sainte-Soulle
la flotte|46.188|-1.327|La Flotte
ile de re|46.202|-1.420|Île de Ré
ile d oleron|45.920|-1.280|Île d'Oléron
le pin la garenne|48.440|0.546|Le Pin-la-Garenne
courgeon|courgeou|48.495|0.633|Courgeon
randonnai|48.660|0.680|Randonnai
mortagne|48.520|0.547|Mortagne-au-Perche
tourouvre|48.591|0.652|Tourouvre
le mans|48.006|0.199|Le Mans
caudebec|49.527|0.727|Caudebec-en-Caux
bayonne|43.493|-1.475|Bayonne
sables d olonne|46.497|-1.785|Les Sables-d'Olonne
beneauville|49.170|-0.220|Béneauville
courson|48.950|-0.130|Courson
bourgueil|bourgeuil|47.282|0.168|Bourgueil
continvoir|47.386|0.230|Continvoir
villefagnan|46.013|0.080|Villefagnan
montreuil sous bois|^montreuil ile de france|48.864|2.443|Montreuil
montreuil sur mer|50.464|1.763|Montreuil-sur-Mer
chalons|48.957|4.365|Châlons-en-Champagne
chatillon sous bagneux|48.800|2.287|Châtillon
motte en bauges|45.680|6.040|La Motte-en-Bauges
cosme de vair|48.270|0.480|Saint-Cosme-en-Vairais
le ponthou|48.560|-3.630|Le Ponthou
servan|saint malo|48.640|-2.010|Saint-Malo
pierre de langon|langon.*gasc|langon.*giron|44.553|-0.249|Langon
charlois|rotterdam|overschie|delfshaven|51.900|4.480|Rotterdam
barendrecht|51.857|4.535|Barendrecht
moergestel|51.546|5.180|Moergestel
saltum|57.272|9.708|Saltum
homburg|50.227|8.618|Homburg
sslingen|esslingen|48.740|9.305|Esslingen
glehn|50.590|6.560|Glehn
rhinebeck|41.927|-73.912|Rhinebeck
^paris| paris( |$)|48.856|2.352|Paris
^rouen|49.443|1.099|Rouen
^(alberta|)alberta canada|53.500|-113.500|Alberta
sacramento|38.580|-121.490|Sacramento'''
R='''normandie|49.0|0.2|Normandy (region)
poitou|46.6|-0.1|Poitou (region)
bretagne|48.1|-2.9|Brittany (region)
ile de france|48.8|2.6|Île-de-France (region)
saintonge|45.75|-0.7|Saintonge (region)
aunis|46.2|-0.9|Aunis (region)
perche|48.5|0.7|Perche (region)
picardie|49.9|2.5|Picardy (region)
touraine|47.3|0.8|Touraine (region)
anjou|47.4|-0.5|Anjou (region)
acadi[ea]|45.0|-64.8|Acadia (region)
sussex|50.95|0.0|Sussex (region)
essex|51.75|0.5|Essex (region)
cambridgeshire|52.35|0.1|Cambridgeshire (region)
yorkshire|54.0|-1.3|Yorkshire (region)'''
def rd(t):
    o={}
    for l in t.split('\n'):
        *k,la,lo,n=l.split('|');o['|'.join(k)]=[float(la),float(lo),n]
    return o
json.dump(dict(re=rd(T),reg=rd(R)),open('hand.json','w'),ensure_ascii=False)

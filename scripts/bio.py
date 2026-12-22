import json,sys,re
sys.path.insert(0,'scripts');from wt import get
import wt
P=wt.P;M=json.load(open('work/match.json'))
keys=['Hamm-1994','Siemens-79','Siemens-80','Siemens-468','Dyck-53','Viot-1','Simon-1204','Simon-3478','Bonesteel-2','Doerksen-80','Fowles-361','Poole-715','Després-89','Raymond-422','Michaud-104','Thiessen-1259']
j=get(dict(action='getPeople',keys=','.join(keys),fields='Id,Name,FirstName,LastNameAtBirth,BirthDate,DeathDate,DataStatus,Father,Mother,Bio'))
for k,v in j[0]['people'].items():
    b=re.sub(r'<ref.*?/?>|</ref>|\{\{.*?\}\}|\[\[[^|\]]*\|?|\]\]|\'\'+',' ',v.get('Bio')or'',flags=re.S);b=re.sub(r'\s+',' ',b)
    ds=v.get('DataStatus') or {}
    print('##',v['Name'],v['BirthDate'],v['DeathDate'],'F',v['Father'],ds.get('Father'),'M',v['Mother'],ds.get('Mother'),'|',b[:1100],'\n')
json.dump(wt.cache,open(wt.C,'w'))

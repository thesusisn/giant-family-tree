import json,subprocess,time,sys
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('data3.json'))['p']
def g(q):
    for t in range(3):
        r=subprocess.run(['curl','-s','-m','40','-X','POST','https://api.wikitree.com/api.php','-d',urlencode({**q,'appId':'treecheck'})],capture_output=True,text=True).stdout
        try:return json.loads(r)
        except Exception:time.sleep(2*(t+1))
ks=[p['wt'] for p in P if p.get('wt') and p['st'] in('v','w')]
ks=list(dict.fromkeys(ks));print(len(ks))
ch=[ks[i:i+50] for i in range(0,len(ks),50)]
B={}
with ThreadPoolExecutor(4) as e:
    for j in e.map(lambda c:g(dict(action='getPeople',keys=','.join(c),fields='Id,Name,Photo,BirthLocation,Bio')),ch):
        for v in ((j or[{}])[0].get('people')or{}).values():
            if v.get('Name'):B[v['Name'].replace(' ','_')]=dict(photo=v.get('Photo'),bio=v.get('bio')or v.get('Bio')or'')
json.dump(B,open('bios.json','w'),ensure_ascii=False)
w=[k for k in B if B[k]['photo']];print(len(B),'bio',sum(len(b['bio'])>200 for b in B.values()),'photo',len(w), 'img refs',sum('mage:' in b['bio'] for b in B.values()))

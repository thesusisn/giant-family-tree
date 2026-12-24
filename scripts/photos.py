import json,os,time,collections,subprocess
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
B=json.load(open('bios.json'));w=[k for k in B if B[k]['photo'] or 'mage:' in B[k]['bio']]
R=json.load(open('photos.json')) if os.path.exists('photos.json') else {}
t0=time.time()
def f(k):
    if k in R or time.time()-t0>90:return
    r=subprocess.run(['curl','-s','-m','20','https://api.wikitree.com/api.php?'+urlencode(dict(action='getPhotos',key=k,limit=30,appId='treecheck'))],capture_output=True,text=True).stdout
    try:R[k]=json.loads(r)[0].get('photos') or []
    except Exception:E.append(r[:80])
E=[]
with ThreadPoolExecutor(5) as e:list(e.map(f,w))
json.dump(R,open('photos.json','w'),ensure_ascii=False)
u={x['ImageName']:x for v in R.values() for x in v}
print(len(w),len(R),len(u),E[:3],len(E),round(time.time()-t0),collections.Counter(x['Type'] for x in u.values()))

import json,subprocess,os,time,io,hashlib
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
Image.MAX_IMAGE_PIXELS=2e8
S=json.load(open('sel.json'));t0=time.time();os.makedirs('../img/r',exist_ok=True);B=[]
name=lambda x:hashlib.md5(x['ImageName'].encode()).hexdigest()[:10]+'.webp'
def f(x):
    o='../img/r/'+name(x);raw='../img/raw/'+x['ImageName']
    if os.path.exists(o) or time.time()-t0>85:return
    try:
        if os.path.exists(raw):d=open(raw,'rb').read()
        else:
            u=x['URL_300'].replace('/thumb','').rsplit('/',1)[0]
            r=subprocess.run(['curl','-s','-f','-m','40','https://www.wikitree.com'+quote(u)],capture_output=True)
            if r.returncode:B.append((r.returncode,u));return
            d=r.stdout
        im=ImageOps.exif_transpose(Image.open(io.BytesIO(d))).convert('RGB');im.thumbnail((1100,1100));im.save(o,quality=48,method=4)
    except Exception as ex:B.append((str(ex)[:60],x['ImageName']))
with ThreadPoolExecutor(5) as e:list(e.map(f,S))
n=os.listdir('../img/r');print(len(n),'of',len(S),B[:4],len(B),sum(os.path.getsize('../img/r/'+f) for f in n)//1000000,'MB',round(time.time()-t0))

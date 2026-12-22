import re,json,sys,collections
L=[l.strip('\ufeff \r\n').replace('\\_','_') for l in open(sys.argv[1],encoding='utf-8-sig')]
L=[l for l in L if l]
I={};F={};cur=None;tag=None;bad=0;tags=collections.Counter()
for l in L:
    m=re.match(r'^(\d+)\s+(@[^@]+@)?\s*(\S+)?\s?(.*)$',l)
    if not m: bad+=1; continue
    n,x,t,v=int(m[1]),m[2],m[3],m[4]
    if n==0:
        cur=None
        if t=='INDI':cur=I.setdefault(x,{'names':[],'ev':[],'famc':[],'fams':[]})
        elif t=='FAM':cur=F.setdefault(x,{'c':[],'ev':[]})
        continue
    if cur is None: continue
    if n==1:
        tag=t;tags[t]+=1
        if t in('SOUR','OBJE'):continue
        if t=='NAME':cur['names'].append(v)
        elif t=='SEX':cur['sex']=v
        elif t in('FAMC','FAMS'):cur[t.lower()].append(l.split()[-1])
        elif t in('HUSB','WIFE'):cur[t]=l.split()[-1]
        elif t=='CHIL':cur['c'].append(l.split()[-1])
        else:cur['ev'].append({'t':t,'v':v})
    elif n==2 and t in('DATE','PLAC','TYPE','NOTE') and tag not in('NAME','SEX','FAMC','FAMS','HUSB','WIFE','CHIL','SOUR','OBJE') and cur['ev']:
        cur['ev'][-1].setdefault(t,v)
json.dump({'I':I,'F':F},open('work/raw.json','w'))
if __name__=='__main__':
    print(len(L),'bad',bad,len(I),len(F),tags)
    root=next(k for k,v in I.items() if sys.argv[2] in v['names'][0]);print(root)
    def par(i):
        r=[]
        for f in dict.fromkeys(I[i]['famc']):
            r.append((F.get(f,{}).get('HUSB'),F.get(f,{}).get('WIFE')))
        return r
    def b(i,t):
        return ' | '.join(e.get('DATE','')+' '+e.get('PLAC','') for e in I[i]['ev'] if e['t']==t)
    seen=set()
    def walk(i,g,p):
        if i in seen: print('  '*g+'^dup',I[i]['names'][0]);return
        seen.add(i)
        if g<=int(sys.argv[2]):print('  '*g+p,I[i]['names'][0],'b',b(i,'BIRT')[:110],'d',b(i,'DEAT')[:80], 'FAMC x%d'%len(set(I[i]['famc'])) if len(set(I[i]['famc']))>1 else '')
        for h,w in par(i):
            for q,s in((h,'F'),(w,'M')):
                if q in I: walk(q,g+1,s)
    walk(root,0,'*');print('ancestors',len(seen))

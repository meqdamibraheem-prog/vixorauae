import json,re,sys,collections
p=sys.argv[1];d=json.load(open(p,encoding='utf-8'));V=1+d['vat']
INSTALL={'playground','water','slides','swings','fitness','benches'}
def L(it):
    n=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',(it.get('d') or '').replace(',','.')) ] if 'cm' in (it.get('d') or '') or '×' in (it.get('d') or '') else []
    return max(n) if n else None
def cls(it):
    k=it['k'];P=round(it['r']*V);l=L(it)
    n=it['ne'].lower()
    if k in INSTALL: return 'i'
    if any(w in n for w in ('spring rider','spring seesaw','merry-go-round','sintered-stone','playhouse','play castle','play centre','climbing rock wall','tube slide tower','dollhouse')): return 'i'
    if k=='parts' and P>600: return 'i'
    if k=='inflatables': return 'i' if (P>=1500 or (l and l>400)) else 'b'
    if k=='trampolines': return 'b' if (P<500 or (l and l<=150)) else 'i'
    if k=='softplay':
        if P>2500 or (l and l>250): return 'i'
    if P>3000 or (l and l>250): return 'i'
    if l is not None:
        return 's' if (l<=100 and P<=350) else 'b'
    return 's' if P<300 else ('b' if P<=1500 else 'i')
out=collections.Counter()
for it in d['items']:
    c=cls(it)
    if c=='i': it.pop('dl',None)
    else: it['dl']=c
    if not it.get('x'): out[(it['k'],c)]+=1
if len(sys.argv)>2:
    json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
for k,v in sorted(out.items()): print(k,v)
vis=[i for i in d['items'] if not i.get('x')]
print('total',collections.Counter(i.get('dl','i') for i in vis))
import random;random.seed(1)
for c in 'sb':
    for i in random.sample([i for i in vis if i.get('dl')==c],8): print(c,i['k'],i['ne'][:40],i.get('d'),round(i['r']*V))

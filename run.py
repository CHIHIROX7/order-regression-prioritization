"""Python 3.10+. No third-party dependencies. Run in this directory."""
import csv, itertools as it, random, statistics as st, sys, time, platform
from pathlib import Path

# Single-product domain. Prices are exact multiples of 0.5.
def bill(x, fault=''):
    n, split, coupon, member, weekday, city = x
    s = 25*n
    d = 0
    if coupon == 'fixed':
        d = 5 if fault=='M4' else 10
    if coupon == 'half' and (s >= 50 if fault=='M1' else s > 50):
        if fault!='D1' or split:
            d = s*(.4 if fault=='M5' else .5)
    if member and (s >= 100 if fault=='M2' else s > 100) and (weekday or fault=='M6'):
        d = 5 if fault=='D2' else d+5
    net = s-d
    free = (s if fault=='M7' else net) >= 200
    if fault=='M3':
        free = net > 200
    if free or city=='GZ' or (city=='SZ' and fault!='M8'):
        return d,0,net
    return d,10,net+10

def oracle(x):
    n, _, c, m, w, city = x
    d = {'none':0,'fixed':10,'half':12.5*n*(n>=3)}[c]+5*(m and w and n>=5)
    due = n*25-d
    freight = 10*(city=='BJ' and due<200)
    return d,freight,due+freight

def lines(x):
    seen=set()
    def hook(frame,event,arg):
        if frame.f_code is bill.__code__ and event=='line':
            seen.add(frame.f_lineno)
        return hook
    sys.settrace(hook)
    try:
        assert bill(x)==oracle(x)
    finally:
        sys.settrace(None)
    return seen

def features(x):
    n,split,c,m,w,city=x
    tags=list(enumerate((n,split,c,m,w,city)))
    pairs=set(it.combinations(tags,2))
    edges=set()
    if c=='half' and n==2: edges.add('coupon')
    if m and w and n==4: edges.add('member')
    if city=='BJ' and 25*n-oracle(x)[0]==200: edges.add('shipping')
    return lines(x),pairs,edges

def choose(order,mode):
    if mode=='R': return order[:32]
    remaining=order.copy()
    used=[set(),set(),set()]
    result=[]
    for _ in range(32):
        def score(i):
            return tuple(len(F[i][j]-used[j]) for j in mode)
        i=max(remaining,key=score)
        remaining.remove(i)
        result.append(i)
        for a,b in zip(used,F[i]): a.update(b)
    return result

X=[x for x in it.product(range(1,19),range(2),['none','fixed','half'],range(2),range(2),['BJ','GZ','SZ']) if x[0]>1 or not x[1]]
F=list(map(features,X))
faults=['D1','D2']+['M'+str(i) for i in range(1,9)]
kills=[{f for f in faults if bill(x,f)!=oracle(x)} for x in X]
assert set.union(*kills)==set(faults)
print(sys.version.split()[0],platform.system(),len(X),[len(set.union(*a)) for a in zip(*F)])
def write(name,rows):
    with open(name+'.csv','w',newline='',encoding='utf8') as out:
        csv.writer(out).writerows(rows)
write('cases',[['id','n','split','coupon','member','weekday','city','discount','shipping','total','detected','lines']]+
      [[i,*x,*oracle(x),' '.join(sorted(kills[i])),' '.join(map(str,sorted(F[i][0])))] for i,x in enumerate(X)])
rows=[['seed','mode','k','lines','pairs','edges','known','mutants','total','faults','ids','ms32']]
for seed in range(50):
    order=list(range(len(X)))
    random.Random(seed).shuffle(order)
    for name,mode in dict(R='R',L=[0],LP=[0,1],LB=[0,2],LBP=[0,2,1]).items():
        start=time.perf_counter()
        seq=choose(order,mode)
        ms=round((time.perf_counter()-start)*1000,3)
        for k in (4,8,16,32):
            ids=seq[:k]
            hit=set.union(*(kills[i] for i in ids))
            rows.append([seed,name,k,*[len(set.union(*(F[i][j] for i in ids))) for j in range(3)],
                         len(hit & set(faults[:2])),len(hit & set(faults[2:])),len(hit),' '.join(sorted(hit)),' '.join(map(str,ids)),ms])
write('runs',rows)
for name in ('R','L','LP','LB','LBP'):
    sub=[r for r in rows if r[1]==name]
    print(name, [st.mean(r[8] for r in sub if r[2]==k) for k in (4,8,16,32)])
    a=[r for r in sub if r[2]==8]
    print([round(st.mean(r[j] for r in a),3) for j in (3,4,5,6,7,8,11)], [sum(f in r[9].split() for r in a) for f in faults])
diff=[a[8]-b[8] for a,b in zip(*[[r for r in rows if r[1]==name and r[2]==8] for name in ('LBP','L')])]
print('wins ties losses',sum(d>0 for d in diff),diff.count(0),sum(d<0 for d in diff),st.stdev(diff))

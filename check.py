"""Run after run.py. Use archived line IDs unless --trace is supplied."""
import csv, itertools, random, statistics, sys
from pathlib import Path

def read(name):
    with open(name+'.csv',newline='') as f:
        return list(csv.DictReader(f))

if '--trace' in sys.argv:
    import order_processor
    import runpy
    traces=[]
    def trace(frame,event,arg):
        if frame.f_code is order_processor.process_order.__code__:
            if event=='call': traces.append(set())
            if event=='line': traces[-1].add(frame.f_lineno)
        return trace
    sys.settrace(trace)
    try:
        runpy.run_path('replay.py')
    finally:
        sys.settrace(None)
    assert len(traces)==1260
    with open('history.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['id','lines'])
        for i,t in enumerate(traces): w.writerow([i,' '.join(map(str,sorted(t)))])
C,H,A,R=map(read,['cases','history','replay','runs'])
assert len(C)==len(A)==len(H)==1260 and len(R)==1000
def bits(items,mem):
    return sum(1<<mem.setdefault(k,len(mem)) for k in set(items))
line,pair,edge={},{},{}
F=[]
for i,(c,h,a) in enumerate(zip(C,H,A)):
    assert str(i)==c['id']==h['id']==a['id']
    tags=[(k,c[k]) for k in ('n','split','coupon','member','weekday','city')]
    n=int(c['n'])
    b=[n==2 and c['coupon']=='half',n==4 and c['member']==c['weekday']=='1',
       c['city']=='BJ' and n*25-float(c['discount'])==200]
    F.append((bits(h['lines'].split(),line),bits([j for j in range(3) if b[j]],edge),
              bits(itertools.combinations(tags,2),pair)))
print('history lines, edges, pairs:',len(line),len(edge),len(pair))
def select(seed,mode):
    order=list(range(len(C)))
    random.Random(seed).shuffle(order)
    l=b=p=0
    selected=[]
    for _ in range(8):
        def score(i):
            x,y,z=F[i]
            return ((x&~l).bit_count(),(y&~b).bit_count() if 'B' in mode else 0,
                    (z&~p).bit_count() if 'P' in mode else 0)
        i=max(order,key=score)
        if mode=='L+' and score(i)[0]==0:
            l=0
            i=max(order,key=score)
        order.remove(i)
        x,y,z=F[i]
        l|=x;b|=y;p|=z
        selected.append(i)
    return selected
def metrics(ids):
    assert len(ids)==len(set(ids))==8
    hits=set().union(*(C[i]['detected'].split() for i in ids))
    labels={A[i]['active'] for i in ids}
    return [len(hits),len(hits-{'M1','M2','M3'}),int({'D1','D2'}<=hits),
            sum(int(A[i]['diff']) for i in ids),int({'D1','D2'}<=labels)]
def report(mode,rows):
    print(mode,*[statistics.mean(x) for x in zip(*rows)])
print('mode, total, excluding boundary, both D rate, failed orders, separate witnesses rate')
for mode in ['R','L','LP','LB','LBP']:
    rows=[r for r in R if r['mode']==mode and r['k']=='8']
    values=[metrics(list(map(int,r['ids'].split()))) for r in rows]
    assert all(int(r['total'])==v[0] for r,v in zip(rows,values))
    report('model '+mode,values)
with open('additional.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['mode','seed','ids','total','excluding_boundary','both','failures','separate'])
    for mode in ['L','L+','LP','LB','LBP']:
        values=[]
        for seed in range(50):
            ids=select(seed,mode)
            values.append(metrics(ids))
            w.writerow([mode,seed,' '.join(map(str,ids)),*values[-1]])
        report('course '+mode,values)


import csv, statistics as st
from pathlib import Path
data=list(csv.DictReader(open('runs.csv')))
cases=list(csv.DictReader(open('cases.csv')))
if Path('replay.csv').exists():
    actual=list(csv.DictReader(open('replay.csv')))
for mode in ['R','L','LP','LB','LBP']:
    rows=[r for r in data if r['mode']==mode and r['k']=='8']
    hits=[set(r['faults'].split()) for r in rows]
    print(mode,'excluding M1-M3',st.mean(len(h-{'M1','M2','M3'}) for h in hits))
    print('both D',sum({'D1','D2'}<=h for h in hits))
    if Path('replay.csv').exists():
        prefix=[[actual[int(i)] for i in r['ids'].split()] for r in rows]
        print('original mean failures',st.mean(sum(int(c['diff']) for c in seq) for seq in prefix),
              'first failure (9=none)',st.mean(next((i for i,c in enumerate(seq,1) if int(c['diff'])),9) for seq in prefix))
    print(rows[0]['ids'],rows[0]['faults'])
    if mode=='LBP':
        for i in rows[0]['ids'].split():
            print(i, list(cases[int(i)].values())[1:-1])

"""Optional local check. Place the course order_processor.py beside this file."""
import csv
from order_processor import process_order

counts={}
with open('cases.csv') as src,open('replay.csv','w',newline='') as dst:
    out=csv.writer(dst)
    out.writerow(['id','active','discount','shipping','total','diff'])
    for r in csv.DictReader(src):
        n=int(r['n'])
        items=[('P002',q) for q in ([1,n-1] if int(r['split']) else [n])]
        order=dict(customer_id='sample',is_member=r['member']=='1',is_weekday=r['weekday']=='1',
                   items=items,coupon_code=dict(none=None,fixed='SAVE10',half='HALFPRICE')[r['coupon']],
                   shipping_address={'city':dict(GZ='Guangzhou',SZ='Shenzhen',BJ='Beijing')[r['city']]})
        actual=process_order(order)
        observed=[actual[k] for k in ('discount','shipping_cost','final_total')]
        expected=list(map(float,[r['discount'],r['shipping'],r['total']]))
        active=' '.join(f for f in r['detected'].split() if f.startswith('D'))
        diff=observed!=expected
        assert diff==bool(active)
        counts[active]=counts.get(active,0)+1
        out.writerow([r['id'],active,*observed,int(diff)])
print(counts)

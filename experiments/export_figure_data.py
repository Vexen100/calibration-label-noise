#!/usr/bin/env python3
"""Export numerical inputs of manuscript Figures 2 and 3 from public saved losses.
No image generation, model training, or source-record processing.
"""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import argparse,csv,io
from itertools import product
HERE=Path(__file__).resolve().parent
DATASETS=('Online Shoppers','Credit Default','Diabetes 130')
LEARNERS=('LR','LightGBM')
SPLITS=('S01','S02','S03','S04','S05')
FLIPS=('flip1','flip2','flip3')
def read(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def csv_text(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true',help='Compare regenerated data with bundled CSV files; no writes');args=parser.parse_args()
    r=read('results.csv');v={(x['dataset'],x['split'],x['learner'],x['method'],x['calibration']):[D(x['nll']),D(x['brier'])] for x in r}
    if len(r)!=len(v) or len(v)!=360:raise ValueError('result inventory')
    points=[];signs=[]
    for ds,l in product(DATASETS,LEARNERS):
        for j,m in enumerate(('nll','brier')):
            gap=lambda s,c:v[ds,s,l,'SMOTENC',c][j]-v[ds,s,l,'None',c][j]
            for name,conds in [('original',('original',)),('flipped',FLIPS)]:
                values=[gap(s,c) for s,c in product(SPLITS,conds)]
                points.append({'dataset':ds,'learner':l,'metric':m,'condition':name,'n':len(values),'mean_gap_times_1000':f'{1000*sum(values)/len(values):.9f}'})
            c=Counter('negative' if x<0 else 'positive' if x>0 else 'zero' for x in (gap(s,f)-gap(s,'original') for s,f in product(SPLITS,FLIPS)))
            signs.append({'dataset':ds,'learner':l,'metric':m,'negative':c['negative'],'zero':c['zero'],'positive':c['positive'],'n':sum(c.values())})
    if len(points)!=24 or len(signs)!=12 or any(x['n']!=15 for x in signs):raise ValueError('figure data inventory')
    for name,rows in [('figure2_points.csv',points),('figure3_signs.csv',signs)]:
        path=HERE/name;data=csv_text(rows)
        if args.check:
            if path.read_text(encoding='utf-8')!=data:raise ValueError('figure data mismatch: '+name)
        else:path.write_text(data,encoding='utf-8')
    print('PASS: 24 Figure 2 numerical points and 12 Figure 3 sign groups from public saved losses; histogram frequencies checked by analysis.py. No images generated.')
if __name__=='__main__':main()

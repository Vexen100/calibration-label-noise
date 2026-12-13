#!/usr/bin/env python3
"""Re-aggregate pooled calibration and control statistics."""
from collections import Counter
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import csv

HERE=Path(__file__).resolve().parent
METHODS=('None','CW','SMOTENC')
LEARNERS=('LR','LightGBM')
DATASETS=('Online Shoppers','Credit Default','Diabetes 130')
SPLITS=('S01','S02','S03','S04','S05')
STATES=('original','flip1','flip2','flip3')
EPS=D('0.000001')
# Pooled sums are supplied to nine decimal places. Allow at most two last-place units.
SUM_TOL=D('0.000000002')
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(name, columns):
    with (HERE/name).open(encoding='utf-8',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        require(tuple(reader.fieldnames or ())==columns,f'{name}: CSV header')
        rows=list(reader)
    require(all(tuple(row)==columns and all(row[k] not in (None,'') for k in columns)
                for row in rows),f'{name}: CSV row schema')
    return rows
def main():
    count_prefixes=('nll_flip_vs_constant','bs_flip_vs_constant','nll_original_vs_raw','nll_flip_vs_raw')
    columns=('method','learner','n_original','n_flipped','sum_raw_nll',
             *(f'{p}_{s}' for p in count_prefixes for s in ('lt','eq','gt')),
             'sum_ece10_original','sum_ece10_flipped','sum_ece5_original','sum_ece5_flipped',
             'sum_abs_bias_flipped','ece10_increased_count','ece5_increased_count','positive_bias_flipped_count')
    rows=read('secondary_pooled.csv',columns);require(len(rows)==6,'six groups')
    require(Counter((r['method'],r['learner']) for r in rows)==Counter((a,l) for a in METHODS for l in LEARNERS),'group inventory')
    keycols=('dataset','split','learner','method','calibration')
    loss=read('results.csv',keycols+('nll','brier'))
    keys=[tuple(r[k] for k in keycols) for r in loss]
    require(len(keys)==360 and len(set(keys))==360 and set(keys)==
            set(product(DATASETS,SPLITS,LEARNERS,METHODS,STATES)), 'loss grid')
    require(all(D(r['nll']).is_finite() and D(r['nll'])>=0 and
                D(r['brier']).is_finite() and 0<=D(r['brier'])<=1 for r in loss), 'loss domain')
    printed=read('published_tables.csv',('table','group','measure','value'))
    cells={(int(r['table']),r['group'],r['measure']):r['value'] for r in printed}
    require(len(cells)==len(printed)==168,'printed cell inventory')
    controls=read('constant_control_pooled.csv',('n_partitions','sum_nll','sum_bs'));require(len(controls)==1 and controls[0]['n_partitions']=='15','control inventory')
    c=controls[0]; nll_sum=D(c['sum_nll']); bs_sum=D(c['sum_bs'])
    # With identical clipped probabilities and binary labels, squared error <= log loss
    # pointwise, and log loss <= -ln(EPS). Both sums use the same 15 partitions.
    require(nll_sum.is_finite() and bs_sum.is_finite() and
            0<nll_sum<=-D(15)*EPS.ln()+SUM_TOL and 0<=bs_sum<=15 and
            bs_sum<=nll_sum+SUM_TOL, 'constant losses joint domain')
    const_nll=nll_sum/15; const_bs=bs_sum/15
    seen=set()
    def compare(t,g,m,x):
        k=t,g,m; printed=cells[k]
        if isinstance(x,str):require(x==printed,f'{k}: {x} != {printed}')
        else:
            # Precision of the manuscript tables, independent of input formatting.
            places=6 if t in (5,6) else (1 if m=='R, %' else 5)
            y=D(printed); unit=D(1).scaleb(-places)
            require(y.is_finite() and abs(x-y)<=unit/2+D('0.000000002'),f'{k}: {x} != {printed}')
        seen.add(k);print(f'T{t} | {g} | {m}: {x} (printed {printed})')
    counts=[('nll_flip_vs_constant',45,'NLL инв. < конст. TRAIN',90),('bs_flip_vs_constant',45,'BS инв. < конст. TRAIN',90),('nll_original_vs_raw',15,'NLL исход. < сырого',30),('nll_flip_vs_raw',45,'NLL инв. < сырого',90)]
    for r in rows:
        require((r['n_original'],r['n_flipped'])==('15','45'),'group sizes')
        require(D(r['sum_raw_nll']).is_finite() and D(r['sum_raw_nll'])>=0,'raw loss sum')
        for prefix,n,_,_ in counts:
            a=[int(r[f'{prefix}_{s}']) for s in ('lt','eq','gt')];require(all(x>=0 for x in a) and sum(a)==n,'sign partition')
            # This executable checks the published fixed study, whose raw comparisons
            # explicitly report no ties. Not a general prohibition on equal scores.
            if prefix in ('nll_original_vs_raw','nll_flip_vs_raw'):
                require(a[1]==0,'published raw comparisons: no ties')
        for suffix,n in [('original',15),('flipped',45)]:
            v5=D(r[f'sum_ece5_{suffix}']);v10=D(r[f'sum_ece10_{suffix}']);require(0<=v5<=v10<=n,'ECE order/range')
        require(0<=D(r['sum_abs_bias_flipped'])<=D(r['sum_ece5_flipped']),'bias order/range')
        for k in ['ece10_increased_count','ece5_increased_count','positive_bias_flipped_count']:
            require(0<=int(r[k])<=45,'diagnostic count')
    for a in METHODS:
        g=[r for r in rows if r['method']==a];s=lambda k:sum(D(r[k]) for r in g)
        nll_raw=s('sum_raw_nll')/30; compare(5,a,'NLL сырой',nll_raw)
        flipped=[D(r['nll']) for r in loss if r['method']==a and r['calibration']!='original'];require(len(flipped)==90,'flipped loss count')
        nll_flip=sum(flipped)/90
        for prefix,_,label,den in counts:compare(6,a,label,f'{int(s(prefix+"_lt"))}/{den}')
        compare(6,'NLL: сырой прогноз',a,nll_flip-nll_raw)
        compare(6,'NLL: константа TRAIN',a,nll_flip-const_nll)
        e10=s('sum_ece10_flipped')/90; b=s('sum_abs_bias_flipped')/90
        for label,field,den in [('ECE10 исход. CAL','sum_ece10_original',30),('ECE10 инв. CAL','sum_ece10_flipped',90),('ECE5 исход. CAL','sum_ece5_original',30),('ECE5 инв. CAL','sum_ece5_flipped',90),('Среднее|b|инв. CAL','sum_abs_bias_flipped',90)]:compare(8,a,label,s(field)/den)
        compare(8,a,'R, %',100*b/e10)
    require(Counter(k[0] for k in seen)=={5:3,6:18,8:18},'cell inventory')
    for k in ['ece10_increased_count','ece5_increased_count','positive_bias_flipped_count']:
        total=sum(int(r[k]) for r in rows);require(total==270,k);print(f'{k}: {total}/270')
    print(f'Constant control: mean NLL={const_nll:.9f}; mean BS={const_bs:.9f}')
    print('PASS: 39 additional printed positions (T5 raw 3, T6 18, T8 18) re-aggregated from pooled inputs and public losses; 270/270 diagnostic counts checked at pooled level.')
    print('Scope: 39 pooled-derived table entries from aggregate inputs.')
if __name__=='__main__':main()

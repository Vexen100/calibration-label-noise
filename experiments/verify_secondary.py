#!/usr/bin/env python3
"""Re-aggregate pooled historical secondary summaries; no model fit or source records."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import csv

HERE=Path(__file__).resolve().parent
METHODS=('None','CW','SMOTENC')
LEARNERS=('LR','LightGBM')
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def main():
    rows=read('secondary_pooled.csv');require(len(rows)==6,'six groups')
    require(Counter((r['method'],r['learner']) for r in rows)==Counter((a,l) for a in METHODS for l in LEARNERS),'group inventory')
    loss=read('results.csv');require(len(loss)==360,'loss inventory')
    cells={(int(r['table']),r['group'],r['measure']):r['value'] for r in read('published_tables.csv')}
    controls=read('constant_control_pooled.csv');require(len(controls)==1 and controls[0]['n_partitions']=='15','control inventory')
    c=controls[0]; const_nll=D(c['sum_nll'])/15; const_bs=D(c['sum_bs'])/15
    require(const_nll>0 and 0<=const_bs<=1,'constant losses')
    seen=set()
    def compare(t,g,m,x):
        k=t,g,m; printed=cells[k]
        if isinstance(x,str):require(x==printed,f'{k}: {x} != {printed}')
        else:
            y=D(printed); unit=D(1).scaleb(y.as_tuple().exponent)
            require(abs(x-y)<=unit/2+D('0.000000002'),f'{k}: {x} != {printed}')
        seen.add(k);print(f'T{t} | {g} | {m}: {x} (printed {printed})')
    counts=[('nll_flip_vs_constant',45,'NLL инв. < конст. TRAIN',90),('bs_flip_vs_constant',45,'BS инв. < конст. TRAIN',90),('nll_original_vs_raw',15,'NLL исход. < сырого',30),('nll_flip_vs_raw',45,'NLL инв. < сырого',90)]
    for r in rows:
        require((r['n_original'],r['n_flipped'])==('15','45'),'group sizes')
        require(D(r['sum_raw_nll']).is_finite() and D(r['sum_raw_nll'])>=0,'raw loss sum')
        for prefix,n,_,_ in counts:
            a=[int(r[f'{prefix}_{s}']) for s in ('lt','eq','gt')];require(all(x>=0 for x in a) and sum(a)==n,'sign partition')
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
    print('LIMIT: pooled inputs are historical summaries, not independently reconstructed per-condition metrics. T4 supports/prevalence, individual ECE/bin data, keys and historical fits are not verified by this script.')
if __name__=='__main__':main()

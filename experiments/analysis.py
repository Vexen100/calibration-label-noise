#!/usr/bin/env python3
"""Recalculate aggregate losses and tabulated comparisons."""
from collections import Counter
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import csv
import statistics

HERE = Path(__file__).resolve().parent
DATASETS = ('Online Shoppers', 'Credit Default', 'Diabetes 130')
SPLITS = ('S01', 'S02', 'S03', 'S04', 'S05')
LEARNERS = ('LR', 'LightGBM')
METHODS = ('None', 'CW', 'SMOTENC')
STATES = ('original', 'flip1', 'flip2', 'flip3')
METRICS = ('nll', 'brier')
T4_MEASURES = ('Мин. положит. CAL', 'Мин. положит. TEST', 'CAL исход., %',
               'CAL инв., ожид., %', 'CAL инв., наблюд., %')
HISTOGRAM_EDGES = {'nll': tuple(map(D, ('-inf', '-3', '-2', '-1', '0', 'inf'))),
                   'brier': tuple(map(D, ('-inf', '-0.4', '-0.2', '0', '0.2', '0.4', 'inf')))}
BASE = list(product(DATASETS, SPLITS, LEARNERS))
PAIRS = list(product(DATASETS, SPLITS, LEARNERS, STATES[1:]))


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(name, columns):
    with (HERE / name).open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        need(tuple(reader.fieldnames or ()) == columns, f'{name}: CSV header')
        rows = list(reader)
    need(all(tuple(row) == columns and all(row[k] not in (None, '') for k in columns)
             for row in rows), f'{name}: CSV row schema')
    return rows


def mean(values):
    values = list(values)
    return sum(values, D(0)) / len(values)


def sd(values):
    values = list(values)
    m = mean(values)
    return (sum((x-m)**2 for x in values)/(len(values)-1)).sqrt()


def round_agrees(value, printed, places, margin=D('0.000000002')):
    printed = D(printed)
    unit = D(1).scaleb(-places)
    return printed.is_finite() and abs(value - printed) <= unit/2 + margin


def table_places(t, g, m):
    # Precision of the manuscript tables, independent of input formatting.
    if t == 2 and m == 'π, %':
        return 2
    if t == 5:
        return 7 if g.startswith(('D BS,', 'I BS vs None,')) else 6
    if t == 6:
        return 6
    if t == 7:
        return 4 if m == 'I(BS)' and ' / ' not in g else 3
    raise ValueError(f'Unspecified table precision: {(t,g,m)}')


def main():
    keycols = ('dataset', 'split', 'learner', 'method', 'calibration')
    records = read('results.csv', keycols + METRICS)
    expected = set(product(DATASETS, SPLITS, LEARNERS, METHODS, STATES))
    need(len(records)==360 and tuple(records[0])==keycols+METRICS, 'result schema')
    values={tuple(r[k] for k in keycols): tuple(D(r[m]) for m in METRICS) for r in records}
    need(len(values)==360 and set(values)==expected, 'result grid')
    need(all(x.is_finite() and x>=0 for r in values.values() for x in r), 'nonfinite or negative loss')
    need(all(v[1]<=1 for v in values.values()), 'Brier range')
    printed=read('published_tables.csv', ('table', 'group', 'measure', 'value'))
    cells={(int(r['table']),r['group'],r['measure']):r['value'] for r in printed}
    need(len(cells)==len(printed)==168, 'printed cell inventory')
    need(Counter(k[0] for k in cells)=={2:12,4:15,5:33,6:18,7:72,8:18}, 'table coverage')
    # Table 4 contains historical summaries, not independently reconstructed values.
    need({k for k in cells if k[0] == 4} ==
         {(4, ds, measure) for ds in DATASETS for measure in T4_MEASURES},
         'Table 4 historical key set')
    verified=set()

    def compare(t,g,m,x,margin=D('0.000000002')):
        key=(t,g,m); p=cells[key]
        ok=(p==x) if isinstance(x,str) else round_agrees(x,p,table_places(t,g,m),margin)
        need(ok, f'published cell mismatch: {key}: {x} vs {p}')
        verified.add(key)

    # Validate the complete LODO schema and unique key set before comparisons.
    lodo_cols = ('excluded_dataset', 'mean_I_NLL_nats_per_record', 'mean_I_BS')
    lodo = read('leave_one_dataset_out.csv', lodo_cols)
    need(len(lodo) == 1 + len(DATASETS), 'leave-one-dataset-out row count')
    lodo_keys = [row['excluded_dataset'] for row in lodo]
    need(len(set(lodo_keys)) == len(lodo_keys) and set(lodo_keys) == {'None', *DATASETS},
         'leave-one-dataset-out key set')
    histogram = read('histogram.csv', ('metric', 'scale', 'left', 'right', 'count'))
    need(Counter(r['metric'] for r in histogram) == {'nll': 5, 'brier': 6}, 'histogram metric coverage')
    lodo_checked = 0
    contrasts={}
    for j,metric in enumerate(METRICS):
        label = 'NLL' if j==0 else 'BS'
        d={a:{(ds,sp,l,c):values[ds,sp,l,a,c][j]-values[ds,sp,l,a,'original'][j] for ds,sp,l,c in PAIRS} for a in METHODS}
        contrast={b:d['SMOTENC'][b]-d['None'][b] for b in PAIRS}
        contrasts[metric]=(d,contrast)
        nneg=sum(x<0 for x in contrast.values())
        npos=sum(x>0 for x in contrast.values())
        nworse=sum(values[ds,sp,l,'SMOTENC',c][j]>values[ds,sp,l,'None',c][j] for ds,sp,l,c in product(DATASETS,SPLITS,LEARNERS,STATES))
        ndeteriorated=sum(x>0 for a in METHODS for x in d[a].values())
        need((len(contrast),nneg,npos,nworse,ndeteriorated)==(90,73 if j==0 else 43,17 if j==0 else 47,120,270), f'{metric} count')
        mean_original={a:mean(values[(*b,a,'original')][j] for b in BASE) for a in METHODS}
        mean_flip={a:mean(values[ds,sp,l,a,c][j] for ds,sp,l,c in PAIRS) for a in METHODS}
        for a in METHODS:
            compare(5,a,f'{label} исход. CAL',mean_original[a])
            compare(5,a,f'{label} инверсия',mean_flip[a])
            compare(5,'D NLL, нат/запись' if j==0 else 'D BS, безразм.',a,mean(d[a].values()))
            compare(5,'I NLL vs None, нат/запись' if j==0 else 'I BS vs None, безразм.',a,mean(d[a].values())-mean(d['None'].values()))
            compare(5,f'{label} после инверсии: метод − None',a,mean_flip[a]-mean_flip['None'])
            print(f'{label:3s} {a:7s} original={mean_original[a]:.9f} flipped={mean_flip[a]:.9f} D={mean(d[a].values()):.9f}')
        print(f'{label}: mean I={mean(contrast.values()):.12f}; negative={nneg}/90; positive={npos}/90; deterioration={ndeteriorated}/270; SMOTENC higher absolute losses={nworse}/120')
        if j==0:
            pct=-100*mean(contrast.values())/mean(d['None'].values())
            need(pct.quantize(D('0.01'))==D('5.19'),'relative change')
            print(f'NLL relative reduction in mean deterioration: {pct:.2f}%')
        # Coarse histogram frequencies of scaled paired contrasts.
        hist=[r for r in histogram if r['metric']==metric]
        need(len(hist)==(5 if j==0 else 6), 'histogram number of bins')
        edges = HISTOGRAM_EDGES[metric]
        # Decimal equality accepts equivalent spellings without relaxing the fixed grid.
        need([(D(h['left']), D(h['right'])) for h in hist] == list(zip(edges, edges[1:])),
             'histogram fixed boundaries')
        for h in hist:
            need(D(h['left']) < D(h['right']), 'histogram interval order')
            need(h['scale']=='1000','histogram units')
            count=sum(D(h['left'])<=1000*x<D(h['right']) for x in contrast.values())
            need(count==int(h['count']),f'histogram mismatch {h}')
        need(sum(int(h['count']) for h in hist)==90,'histogram total')
        # Leave one dataset out; table uses 'None' for the pooled result.
        for row in lodo:
            ex=row['excluded_dataset']
            val=mean(x for b,x in contrast.items() if b[0]!=ex)
            col='mean_I_NLL_nats_per_record' if j==0 else 'mean_I_BS'
            expected_value = D(row[col])
            # Archived LODO means use seven decimal places; input formatting
            # must not relax the rounding tolerance.
            need(expected_value.is_finite() and abs(val - expected_value) <= D('0.000000052'),
                 f'leave-one-dataset-out {ex} {metric}')
            lodo_checked += 1
    nd,ni=contrasts['nll']; bd,bi=contrasts['brier']
    # Table 7A: dataset, classifier and overall summaries.
    groups=[('Источник: '+ds,[b for b in PAIRS if b[0]==ds]) for ds in DATASETS]
    groups += [('Модель: '+l,[b for b in PAIRS if b[2]==l]) for l in LEARNERS]
    groups += [('Все источники',PAIRS)]
    scaled=D(1000); tol=D('0.000003')
    for group,keys in groups:
        compare(7,group,'n',str(len(keys)))
        compare(7,group,'D NLL None',scaled*mean(nd['None'][k] for k in keys),tol)
        compare(7,group,'D NLL SMOTENC',scaled*mean(nd['SMOTENC'][k] for k in keys),tol)
        compare(7,group,'I(NLL)',scaled*mean(ni[k] for k in keys),tol)
        compare(7,group,'SD I(NLL)',scaled*sd(ni[k] for k in keys),tol)
        compare(7,group,'I(BS)',scaled*mean(bi[k] for k in keys),tol)
    for ds,l in product(DATASETS,LEARNERS):
        group=f'{ds} / {l}'; keys=[b for b in PAIRS if b[0]==ds and b[2]==l]
        compare(7,group,'n','15')
        compare(7,group,'I(NLL)',scaled*mean(ni[k] for k in keys),tol)
        compare(7,group,'SD I(NLL)',scaled*sd(ni[k] for k in keys),tol)
        compare(7,group,'I(NLL)<0из 15',f'{sum(ni[k]<0 for k in keys)}/15')
        compare(7,group,'I(BS)',scaled*mean(bi[k] for k in keys),tol)
        compare(7,group,'I(BS)<0из 15',f'{sum(bi[k]<0 for k in keys)}/15')
    core=len(verified)
    need(core==102,'T5/T7 core cell count')
    for ds in DATASETS:
        count=D(cells[2,ds,'Записей']); positive=D(cells[2,ds,'n₊'])
        compare(2,ds,'π, %',100*positive/count)
    # Check algebraic relationships between reported values.
    for a in METHODS:
        raw=D(cells[5,a,'NLL сырой']); flip=D(cells[5,a,'NLL инверсия'])
        compare(6,'NLL: сырой прогноз',a,flip-raw,D('0.000001'))
        bias=D(cells[8,a,'Среднее|b|инв. CAL']); ece=D(cells[8,a,'ECE10 инв. CAL']); half=D('0.000005')
        r=D(cells[8,a,'R, %'])
        need(100*(bias-half)/(ece+half)<=r+D('0.05') and 100*(bias+half)/(ece-half)>=r-D('0.05'),f'rounded ratio {a}')
        verified.add((8,a,'R, %'))
    need(lodo_checked == (1 + len(DATASETS))*len(METRICS), 'leave-one-dataset-out coverage')
    print(f'PASS: {core} Table 5/7 cells recalculated from saved losses, {len(verified)-core} printed arithmetic checks, 11 histogram bins, {lodo_checked} leave-one-dataset-out means. See docs/check_map.md for the input of each reported entry.')
    for ds,sp in product(DATASETS,SPLITS):
        # Descriptive subgroup summary.
        need(len([k for k in PAIRS if k[0]==ds and k[1]==sp])==6,'dataset/split structure')
    print('PASS_AGGREGATE_ANALYSIS: 360 condition-level loss estimates; 90 contrasts per metric.')


if __name__ == '__main__':
    main()

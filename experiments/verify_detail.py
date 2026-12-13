#!/usr/bin/env python3
"""Verify historical aggregate summaries; no raw records or model fitting."""
import csv, hashlib, itertools, math, statistics, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
DATASETS=('Online Shoppers','Credit Default','Diabetes 130')
SPLITS=('S01','S02','S03','S04','S05')
LEARNERS=('LR','LightGBM'); METHODS=('None','CW','SMOTENC')
STATES=('original','flip1','flip2','flip3')
KEY=('dataset','split','learner','method')
FAMILY=dict(zip(DATASETS,('F01','F11','F36'))); SEED=dict(zip(SPLITS,(101,211,307,401,503)))
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(name,keys,expected):
    with (HERE/name).open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f,strict=True))
    result={tuple(r[k] for k in keys):r for r in rows}
    require(len(rows)==len(result)==len(expected) and set(result)==set(expected),name+' inventory')
    return result
def close(a,b,tol=2e-9): return abs(a-b)<=tol

def seed_for(namespace,*parts):
    payload=bytearray(b'R14_TP3_GENERATED_ONLY_V1\x00')
    for value in (namespace,*parts):
        token=str(value).encode('utf-8');payload.extend(len(token).to_bytes(4,'little'));payload.extend(token)
    return int.from_bytes(hashlib.sha256(payload).digest()[:8],'little')

def main():
    grid=list(itertools.product(DATASETS,SPLITS,LEARNERS,METHODS)); routes=list(itertools.product(DATASETS,SPLITS)); full=[(*k,c) for k in grid for c in STATES]
    counts=read('partition_counts.csv',('dataset','split','role'),[(*k,c) for k in routes for c in ('TRAIN','CAL','TEST')])
    masks=read('mask_summaries.csv',('dataset','split','calibration'),[(*k,c) for k in routes for c in STATES[1:]])
    raw=read('raw_nll.csv',KEY,grid); diag=read('diagnostics.csv',KEY+('calibration',),full); loss=read('results.csv',KEY+('calibration',),full)
    pooled=read('secondary_pooled.csv',('method','learner'),list(itertools.product(METHODS,LEARNERS)))
    const={}; qvalues=[]
    for ds,split in routes:
        parts=[counts[ds,split,r] for r in ('TRAIN','CAL','TEST')]
        for p in parts: require(0<int(p['positive'])<int(p['n']) and 0<int(p['groups'])<=int(p['n']),'partition domain')
        tr,ca,te=parts; p=int(tr['positive'])/int(tr['n']); r=int(te['positive'])/int(te['n'])
        const[ds,split]=(-r*math.log(p)-(1-r)*math.log1p(-p),r*(1-p)**2+(1-r)*p*p)
        n=int(ca['n']); pos=int(ca['positive'])
        for c in STATES[1:]:
            m=masks[ds,split,c]; k,z,o=(int(m[x]) for x in ('k','zero_to_one','one_to_zero')); require(int(m['n_cal'])==n and k==(n+5)//10 and z+o==k and 0<=z<=n-pos and 0<=o<=pos,'mask counts');qvalues.append(k/n)
            require(len(m['local_sha256'])==64 and all(t in '0123456789abcdef' for t in m['local_sha256']),'mask hash')
    with (HERE/'published_tables.csv').open(encoding='utf-8') as f:
        cells={(int(r['table']),r['group'],r['measure']):float(r['value']) for r in csv.DictReader(f) if r['table'] in ('2','4')}
    for ds in DATASETS:
        original=[]; expected=[]; observed=[]
        for split in SPLITS:
            ca=counts[ds,split,'CAL']; n=int(ca['n']); pos=int(ca['positive']); pi=pos/n
            original.append(pi)
            for c in STATES[1:]:
                m=masks[ds,split,c]; q=int(m['k'])/n
                expected.append(q+(1-2*q)*pi)
                observed.append((pos+int(m['zero_to_one'])-int(m['one_to_zero']))/n)
            for col,measure in [('n','Записей'),('positive','n₊'),('groups','Групп')]:
                require(sum(int(counts[ds,split,role][col]) for role in ('TRAIN','CAL','TEST'))==cells[2,ds,measure],'Table 2 recorded totals')
        for role in ('CAL','TEST'):
            require(min(int(counts[ds,s,role]['positive']) for s in SPLITS)==cells[4,ds,'Мин. положит. '+role],'Table 4 minima')
        for values,measure in [(original,'CAL исход., %'),(expected,'CAL инв., ожид., %'),(observed,'CAL инв., наблюд., %')]:
            require(abs(100*statistics.mean(values)-cells[4,ds,measure])<=0.0050001,'Table 4 proportions')
    for k,x in diag.items():
        b,e5,e10=(float(x[c]) for c in ('bias','ece5','ece10'));require(math.isfinite(b) and abs(b)<=e5+1e-14 and e5<=e10+1e-14 and e10<=1,'diagnostic domain')
    signs=[]
    for ds,split,l in itertools.product(DATASETS,SPLITS,LEARNERS):
        for c in STATES[1:]:
            def contrast(metric): return (float(diag[ds,split,l,'SMOTENC',c][metric])-float(diag[ds,split,l,'SMOTENC','original'][metric]))-(float(diag[ds,split,l,'None',c][metric])-float(diag[ds,split,l,'None','original'][metric]))
            signs.append((contrast('ece5')>0)-(contrast('ece5')<0)!=(contrast('ece10')>0)-(contrast('ece10')<0))
    require(sum(signs)==28,'ECE sign disagreements')
    for m,l in itertools.product(METHODS,LEARNERS):
        keys=[k for k in grid if k[2:]==(l,m)]; row=pooled[m,l]
        require(close(sum(float(raw[k]['nll']) for k in keys),float(row['sum_raw_nll'])),'raw pooled')
        for metric in ('ece5','ece10'):
            for label,states in [('original',STATES[:1]),('flipped',STATES[1:])]:
                require(close(sum(float(diag[(*k,c)][metric]) for k in keys for c in states),float(row[f'sum_{metric}_{label}'])),'ECE pooled')
            require(sum(float(diag[(*k,c)][metric])>float(diag[(*k,'original')][metric]) for k in keys for c in STATES[1:])==int(row[f'{metric}_increased_count']),'ECE increases')
        require(close(sum(abs(float(diag[(*k,c)]['bias'])) for k in keys for c in STATES[1:]),float(row['sum_abs_bias_flipped'])),'bias pooled')
        for metric,ref,stem,states in [('nll','constant','nll_flip_vs_constant',STATES[1:]),('brier','constant','bs_flip_vs_constant',STATES[1:]),('nll','raw','nll_original_vs_raw',STATES[:1]),('nll','raw','nll_flip_vs_raw',STATES[1:])]:
            ds=[float(loss[(*k,c)][metric])-(const[k[:2]][0 if metric=='nll' else 1] if ref=='constant' else float(raw[k]['nll'])) for k in keys for c in states]
            require([sum(v<0 for v in ds),sum(v==0 for v in ds),sum(v>0 for v in ds)]==[int(row[stem+'_'+x]) for x in ('lt','eq','gt')],'control counts')
        require(sum(float(diag[(*k,c)]['bias'])>0 for k in keys for c in STATES[1:])==int(row['positive_bias_flipped_count']),'bias signs')
    require(all(float(loss[(*k,'original')][metric])<const[k[:2]][j] for k in grid for j,metric in enumerate(('nll','brier'))),'90 original wins')
    with (HERE/'constant_control_pooled.csv').open() as f: row=next(csv.DictReader(f))
    for j,c in enumerate(('sum_nll','sum_bs')):require(close(sum(v[j] for v in const.values()),float(row[c])),'constant pooled')
    print('PASS: 45 partition counts; 45 mask count summaries; 90 raw NLL; 360 condition diagnostics; Table 2 totals and all 15 Table 4 entries from historical summaries.')
    print('ECE5/ECE10 sign disagreements: 28/90; original vs TRAIN constant: 90/90 for each loss.')
    for m in METHODS:
        v=[float(diag[(*k,'original')]['bias']) for k in grid if k[-1]==m];print(f'{m}: original mean bias {statistics.mean(v):+.9f}')
    for ds in DATASETS: print(ds, 'TRAIN constant NLL/BS:',*(f'{statistics.mean(const[ds,s][j] for s in SPLITS):.9f}' for j in range(2)))
    if '--regenerate-masks' in sys.argv:
        import numpy as np
        require(np.__version__=='2.3.5','Use historical NumPy 2.3.5 for exact mask regeneration')
        for (ds,split,c),m in masks.items():
            rng=np.random.Generator(np.random.PCG64DXSM(seed_for('CAL_MASK',FAMILY[ds],SEED[split],int(c[-1])-1)))
            ix=np.sort(rng.choice(int(m['n_cal']),size=int(m['k']),replace=False)); h=hashlib.sha256(''.join(f'{i}\n' for i in ix).encode('ascii')).hexdigest();require(h==m['local_sha256'],'mask local positions')
        print('PASS: 45/45 regenerated local mask hashes (NumPy 2.3.5).')
    params=read('calibrator_summary.csv',('method','calibration'),list(itertools.product(METHODS,('original','flipped'))))
    for (m,c),row in params.items():
        n=int(row['n']); amin,amean,bmean=(float(row[k]) for k in ('alpha_min','alpha_mean','beta_mean'))
        require(n==(30 if c=='original' else 90),'calibrator summary counts')
        require(all(math.isfinite(v) for v in (amin,amean,bmean)) and 0<amin<=amean and int(row['alpha_nonpositive_count'])==0,'calibrator alpha positivity')
        require(0<int(row['max_n_iter'])<=14,'calibrator iteration summary')
    require(max(int(r['max_n_iter']) for r in params.values())==14,'maximum calibrator iterations')
    for m in METHODS:
        a,b=params[m,'original'],params[m,'flipped']
        require(float(b['alpha_mean'])<float(a['alpha_mean']),'mean alpha direction')
        require((float(b['beta_mean'])<float(a['beta_mean']) if m=='None' else float(b['beta_mean'])>float(a['beta_mean'])),'mean beta direction')
    print('PASS: six historical fitted-parameter summaries; 360 positive alpha values reported, mean directions and maximum iterations verified from summaries.')
    print('Scope: saved aggregate summaries only; no source rows, native indices, individual fitted parameters or predictions.')
if __name__=='__main__':main()

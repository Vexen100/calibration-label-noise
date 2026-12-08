"""Selected function definitions from the archived implementation.
The original experiment driver and its random-key specification are not included.
"""
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from imblearn.over_sampling import SMOTE, SMOTENC
from lightgbm import LGBMClassifier

K = 5
IND_PREFIX = "__TP3_MISSING_FLAG__"

class ContractError(ValueError):
    def __init__(self, code: str, detail: str):
        self.code = code
        super().__init__(f"FAILED_INCOMPLETE:{code}:{detail}")


def binary(y):
    v=np.asarray(y)
    if v.ndim!=1 or not np.isin(v,[0,1]).all() or v.dtype.kind not in 'iub':
        raise ContractError('TARGET_TOKEN_UNEXPECTED','Generated binary integer tokens must be exactly 0/1')
    return v.astype(np.int8)


def balanced_weights(y):
    y=binary(y);counts=np.bincount(y,minlength=2)
    if not all(counts):raise ContractError('TRAIN_ONE_CLASS','CW impossible')
    return len(y)/(2*counts[y].astype(float))


def oversample_train(X:pd.DataFrame,y,catidx,seed):
    y=binary(y);count=np.bincount(y,minlength=2)
    if any(count<K+1):raise ContractError('MINORITY_LESS_THAN_KPLUS1','SMOTE k=5 needs 6 minority examples')
    if len(catidx)==len(X.columns):raise ContractError('ALL_CATEGORICAL','No automatic SMOTEN fallback')
    if catidx:
        sm=SMOTENC(categorical_features=catidx,k_neighbors=K,sampling_strategy=1.0,random_state=seed)
    else:sm=SMOTE(k_neighbors=K,sampling_strategy=1.0,random_state=seed)
    with warnings.catch_warnings(record=True) as bag:
        warnings.simplefilter('always')
        Xn,yn=sm.fit_resample(X,y)
    if bag:raise ContractError('OVERSAMPLER_WARNING',';'.join(str(w.message) for w in bag))
    Xn=pd.DataFrame(Xn,columns=X.columns)
    for col in Xn.columns:
        if col.startswith(IND_PREFIX):
            # SMOTENC categorical recovery can return int/str; normalized discrete category encodings only.
            def canon(v):
                if str(v) in ('0','0.0'):return '0'
                if str(v) in ('1','1.0'):return '1'
                raise ContractError('FRACTIONAL_INDICATOR',str(v))
            Xn[col]=Xn[col].map(canon)
    return Xn,np.asarray(yn,dtype=np.int8)


def model_for(learner,seed):
    # v4 P05: seeded base LR uses cap 10000; seed=None is the existing P12 Platt path.
    if learner=='LR':return LogisticRegression(C=1,solver='lbfgs',l1_ratio=0.,max_iter=2000 if seed is None else 10000,tol=1e-6,random_state=seed)
    if learner=='LGBM':return LGBMClassifier(objective='binary',n_estimators=300,learning_rate=.05,num_leaves=31,min_child_samples=20,n_jobs=1,deterministic=True,force_col_wise=True,random_state=seed,verbosity=-1,subsample=1.,colsample_bytree=1.)
    raise ContractError('UNKNOWN_LEARNER',learner)

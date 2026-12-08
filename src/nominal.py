"""P10 candidate, pure TRAIN state plus fixed encoding of GENERATED_ONLY fixtures."""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder

MISSING = '__TP3_MISSING__'
UNSEEN = '__TP3_UNSEEN__'
LITERAL = 'L:'
FLAG = '__TP3_MISSING_FLAG__'


class Incomplete(ValueError):
    """An incomplete computation cannot produce a pooled primary result."""


def require(condition, code):
    if not condition:
        raise Incomplete(code)


@dataclass(frozen=True)
class Numeric:
    median: float
    mean: float
    scale: float
    missing_train: int


def number(series):
    require(pd.api.types.is_numeric_dtype(series.dtype) and
            not pd.api.types.is_bool_dtype(series.dtype) and
            not pd.api.types.is_complex_dtype(series.dtype), 'NUMERIC_DTYPE')
    values = series.to_numpy(dtype=np.float64, na_value=np.nan)
    require(not np.isinf(values).any(), 'NUMERIC_NONFINITE')
    return values


def literal(value, declared_missing):
    if value is None or value is pd.NA or (isinstance(value, (float, np.floating)) and np.isnan(value)):
        return MISSING
    require(isinstance(value, str), 'NOMINAL_NOT_LITERAL_STRING')
    return MISSING if value in declared_missing else LITERAL + value


class Transform:
    def __init__(self, schema):
        self.columns = tuple(schema['ordered_X'])
        num = tuple(schema['native_numeric_positions'])
        nominal = tuple(schema['native_categorical_positions'])
        require(len(set(self.columns)) == len(self.columns) and
                all(not c.startswith(FLAG) for c in self.columns), 'SCHEMA_NAMES')
        require(sorted(num + nominal) == list(range(len(self.columns))), 'SCHEMA_POSITIONS')
        require(bool(num), 'ALL_CATEGORICAL_NO_FALLBACK')
        self.nums = tuple(self.columns[i] for i in sorted(num))
        self.nominals = tuple(self.columns[i] for i in sorted(nominal))
        self.missing_literals = {k: set(v) for k, v in schema.get('categorical_missing_literal_map', {}).items()}
        require(set(self.missing_literals) <= set(self.nominals) and all(
            all(isinstance(value, str) and value not in (MISSING, UNSEEN) for value in values)
            for values in self.missing_literals.values()), 'INVALID_MISSING_MAP')
        self.state = None

    def check(self, frame):
        require(tuple(frame.columns) == self.columns and len(frame) > 0, 'SOURCE_X_ORDER_OR_EMPTY')

    def fit(self, train):
        self.check(train)
        require(self.state is None, 'TRAIN_STATE_ALREADY_FROZEN')
        numerics = {}
        for col in self.nums:
            raw = number(train[col])
            absent = np.isnan(raw)
            require(not absent.all(), 'TRAIN_ALL_MISSING_NUMERIC')
            median = float(np.nanmedian(raw))
            filled = np.where(absent, median, raw)
            mean = float(filled.mean())
            scale = float(filled.std(ddof=0))
            require(np.isfinite([median, mean, scale]).all(), 'TRAIN_NUMERIC_SUMMARY_NONFINITE')
            numerics[col] = Numeric(median, mean, scale or 1., int(absent.sum()))
        vocab = {}
        for col in self.nominals:
            values = {literal(v, self.missing_literals.get(col, ())) for v in train[col]}
            vocab[col] = tuple(sorted(values - {MISSING}))
        flags = tuple(col for col in self.nums if numerics[col].missing_train)
        self.preorder = self.columns + tuple(FLAG + c for c in flags)
        self.categories = self.nominals + tuple(FLAG + c for c in flags)
        self.cat_positions = tuple(self.preorder.index(c) for c in self.categories)
        self.state = (numerics, vocab, flags)
        return self

    def summary(self):
        numerics, vocab, flags = self.state
        return {'numeric': {k: vars(v) for k, v in numerics.items()}, 'vocabulary': vocab,
                'train_missing_flags': flags, 'pre_ohe_order': self.preorder,
                'pre_ohe_categorical_positions': self.cat_positions}

    def transform(self, frame):
        self.check(frame)
        require(self.state is not None, 'TRAIN_STATE_REQUIRED')
        numerics, vocab, flags = self.state
        out, audit = {}, {}
        for col in self.columns:
            if col in numerics:
                s = numerics[col]
                raw = number(frame[col])
                missing = np.isnan(raw)
                values = (np.where(missing, s.median, raw) - s.mean) / s.scale
                require(np.isfinite(values).all(), 'TRANSFORM_NUMERIC_NONFINITE')
                out[col] = values
                if col in flags:
                    out[FLAG + col] = np.where(missing, '1', '0')
                audit[col] = {'n': len(raw), 'missing': int(missing.sum()), 'train_missing': s.missing_train,
                              'flag': col in flags, 'first_missing_after_train': bool(missing.any() and not s.missing_train)}
            else:
                values = [literal(v, self.missing_literals.get(col, ())) for v in frame[col]]
                known = set(vocab[col])
                out[col] = [v if v == MISSING or v in known else UNSEEN for v in values]
                unseen = out[col].count(UNSEEN)
                audit[col] = {'n': len(values), 'unseen': unseen, 'unseen_rate': unseen / len(values),
                              'missing': values.count(MISSING)}
        return pd.DataFrame(out, columns=self.preorder), audit

    def encode(self, resampled_train, *holds):
        require(all(tuple(frame.columns) == self.preorder for frame in (resampled_train, *holds)), 'PRE_OHE_ORDER')
        _, vocab, _ = self.state
        levels = {c: vocab[c] + (MISSING, UNSEEN) for c in self.nominals}
        levels.update({c: ('0', '1') for c in self.categories if c.startswith(FLAG)})
        require(all(set(resampled_train[c]) <= set(levels[c]) - {UNSEEN} for c in self.categories),
                'INVALID_RESAMPLED_CATEGORY_OR_UNSEEN_IN_TRAIN')
        semantic_names = [('numeric', c) for c in self.nums]
        semantic_names.extend(('categorical', c, level) for c in self.categories for level in levels[c])
        names = [f'f{i:04d}' for i in range(len(semantic_names))]
        unseen_positions = [i for i, n in enumerate(semantic_names) if len(n) == 3 and n[-1] == UNSEEN]
        encoder = None
        if self.categories:
            cats = list(self.categories)
            encoder = OneHotEncoder(categories=[list(levels[c]) for c in cats], handle_unknown='error',
                                    sparse_output=False, dtype=np.float64)
            encoder.fit(resampled_train[cats])

        def apply(frame):
            nums = frame[list(self.nums)].to_numpy(dtype=np.float64)
            matrix = np.hstack((nums, encoder.transform(frame[cats]))) if encoder else nums
            require(np.isfinite(matrix).all(), 'ENCODE_NONFINITE')
            return pd.DataFrame(matrix, columns=names)

        encoded = [apply(frame) for frame in (resampled_train, *holds)]
        require(not encoded[0].iloc[:, unseen_positions].to_numpy().any(), 'UNSEEN_COLUMN_LEARNED')
        return encoded, dict(zip(names, semantic_names)), unseen_positions

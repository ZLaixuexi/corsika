#!/usr/bin/env python3
"""Compare v5 (MUPRI=2) full 1 PeV showers with original full showers."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from parse_dat import parse_dat_words
from scipy import stats

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'

def counts(f):
    w = parse_dat_words(f).astype(np.float64)
    if len(w) == 0:
        return None
    pid = (np.abs(w[:, 0]) // 1000).astype(np.int64)
    keep = np.isin(pid, [1, 2, 3, 5, 6])
    p = pid[keep]
    mu = (p == 5) | (p == 6)
    em = np.isin(p, [1, 2, 3])
    if mu.any():
        mw = w[keep][mu]
        e = np.sqrt(mw[:, 1]**2 + mw[:, 2]**2 + mw[:, 3]**2 + 0.105658**2) - 0.105658
        n1 = int((e >= 1.0).sum())
    else:
        n1 = 0
    return int(mu.sum()), n1, int(em.sum())

orig, v5 = [], []
for i in range(100):
    a = counts(f'{ROOT}/v3_test/d1pev/q100/DAT{4000+i:06d}')
    b = counts(f'{ROOT}/v5_test/new_full_1pev/DAT{66000+i:06d}')
    if a and b:
        orig.append(a); v5.append(b)
orig = np.array(orig); v5 = np.array(v5)
np.savez(f'{ROOT}/corsika-v5-github/data/validation_1pev_counts.npz', orig=orig, v5=v5)
print('n=', len(orig))
for j, name in enumerate(['Nmu', 'Nmu_ge1GeV', 'Nem']):
    ks = stats.ks_2samp(orig[:, j], v5[:, j])
    print(f'{name}: orig {orig[:,j].mean():.1f}+-{orig[:,j].std():.1f} | '
          f'v5 {v5[:,j].mean():.1f}+-{v5[:,j].std():.1f} | KS p={ks.pvalue:.3f}')

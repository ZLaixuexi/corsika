#!/usr/bin/env python3
"""Compute data needed for figures: 100 TeV validation counts and muon curves."""
import os, re, sys, glob
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from parse_dat import parse_dat_words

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
for i in range(200):
    a = counts(f'{ROOT}/v4_test/100tev/A_orig/DAT{7000+i:06d}')
    b = counts(f'{ROOT}/v5_test/new_100tev/DAT{8300+i:06d}')
    if a and b:
        orig.append(a); v5.append(b)
np.savez(os.path.join(ROOT, 'corsika-v5-github/data/validation_100tev_counts.npz'),
         orig=np.array(orig), v5=np.array(v5))
print('100TeV counts saved', len(orig))

def parse_curve(out):
    ks, ts = [], []
    with open(out, errors='ignore') as fh:
        for line in fh:
            if 'MUCUT-MUON:' not in line:
                continue
            m = re.search(r'K=\s*(\d+).*TCPU=\s*(\S+)', line)
            if m:
                ks.append(int(m.group(1))); ts.append(float(m.group(2)))
    if not ks:
        return None
    ks = np.array(ks, dtype=float); ts = np.array(ts)
    ts = ts - ts[0]
    return ts, ks

curves = {}
for lab, d in [('1PeV', 'new_s1pev_n700'), ('10PeV', 'new_s10pev_n12600'), ('30PeV', 'new_s30pev_n34600')]:
    cs = []
    for out in sorted(glob.glob(f'{ROOT}/v5_test/{d}/RUN*.out')):
        if 'END OF RUN' not in open(out, errors='ignore').read():
            continue
        c = parse_curve(out)
        if c:
            cs.append(c)
    max_t = max(c[0][-1] for c in cs)
    tg = np.logspace(-2, np.log10(max_t * 1.05), 300)
    M = np.array([np.interp(tg, t, k, left=0, right=k[-1]) for t, k in cs])
    q16, q50, q84 = [np.percentile(M, p, axis=0) for p in (16, 50, 84)]
    curves[lab] = (tg, q16, q50, q84)
    print(lab, 'n=', len(cs), 'max_t=', max_t)
np.savez(os.path.join(ROOT, 'corsika-v5-github/data/muon_curves.npz'),
         **{f'{k}_{n}': v for k, arr in curves.items() for n, v in zip(['t','q16','q50','q84'], arr)})
print('curves saved')

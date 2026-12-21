#!/usr/bin/env python3
"""Validate MUCUT counting/logs against an independent parse of the DAT files."""
import os, re, sys, glob
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from parse_dat import parse_dat_words

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
MASS_MU = 0.105658

def fnum(x):
    try:
        return float(x)
    except ValueError:
        return np.nan

def parse_log(out):
    k_mu, e_mu, t_mu = [], [], []
    w_k, w_e, w_x, w_y, w_t = [], [], [], [], []
    for line in open(out, errors='ignore'):
        if 'MUCUT-MUON:' in line:
            m = re.search(r'K=\s*(\d+)\s+EKIN=\s*(\S+).*TCPU=\s*(\S+)', line)
            if m:
                k_mu.append(int(m.group(1))); e_mu.append(fnum(m.group(2))); t_mu.append(fnum(m.group(3)))
        elif 'MUCUT-WRITTEN:' in line:
            m = re.search(r'K=\s*(\d+)\s+EKIN=\s*(\S+)\s+X=\s*(\S+)\s+Y=\s*(\S+)\s+T=\s*(\S+)', line)
            if m:
                w_k.append(int(m.group(1))); w_e.append(fnum(m.group(2)))
                w_x.append(fnum(m.group(3))); w_y.append(fnum(m.group(4))); w_t.append(fnum(m.group(5)))
    return (np.array(k_mu), np.array(e_mu), np.array(t_mu),
            np.array(w_k), np.array(w_e), np.array(w_x), np.array(w_y), np.array(w_t))

def validate(d, runs, tag):
    rows = []
    max_res = np.zeros(4)
    n_mismatch = 0
    for r in runs:
        out = f'{ROOT}/{d}/RUN{r}.out'
        dat = f'{ROOT}/{d}/DAT{r:06d}'
        if not (os.path.exists(out) and os.path.exists(dat)):
            continue
        if 'END OF RUN' not in open(out, errors='ignore').read():
            continue
        k_mu, e_mu, t_mu, w_k, w_e, w_x, w_y, w_t = parse_log(out)
        w = parse_dat_words(dat).astype(np.float64)
        code = np.abs(w[:, 0])
        pid = (code // 1000).astype(np.int64)
        lev = (code % 10).astype(np.int64)
        mu = (pid == 5) | (pid == 6)
        E = np.sqrt(w[mu, 1]**2 + w[mu, 2]**2 + w[mu, 3]**2 + MASS_MU**2) - MASS_MU
        n_dat_mu = int(mu.sum())
        n_dat_ge1 = int((E >= 1.0).sum())
        n_written = len(w_e)
        n_counted = len(e_mu)
        if n_dat_mu != n_written or n_dat_ge1 != n_counted:
            n_mismatch += 1
        # residuals only if same order/length
        if n_dat_mu == n_written and n_dat_ge1 == n_counted and n_written > 0:
            # DAT muons are in file order; compare with MUCUT-WRITTEN
            dx = np.abs(w[mu, 4] - w_x)
            dy = np.abs(w[mu, 5] - w_y)
            dt = np.abs(w[mu, 6] - w_t)
            de = np.abs(E - w_e)
            def nmax(a):
                a = a[np.isfinite(a)]
                return float(a.max()) if len(a) else 0.0
            max_res = np.maximum(max_res, [nmax(de), nmax(dx), nmax(dy), nmax(dt)])
        rows.append((r, n_dat_mu, n_written, n_dat_ge1, n_counted,
                     int(k_mu[-1]) if len(k_mu) else 0))
    rows = np.array(rows, dtype=float)
    print(tag, 'events', len(rows), 'mismatch', n_mismatch,
          'max residual E/X/Y/T', max_res)
    return rows, max_res, n_mismatch

r100, res100, mis100 = validate('v5_test/100tev', range(8300, 8500), '100TeV')
r1, res1, mis1 = validate('v5_test/s1pev_n700', range(63000, 63100), '1PeV')
# one sample event for 10 and 30 PeV
r10, res10, mis10 = validate('v5_test/s10pev_n12600', [65000], '10PeV(1ev)')
r30, res30, mis30 = validate('v5_test/s30pev_n34600', [64000], '30PeV(1ev)')
np.savez(f'{ROOT}/corsika-v5-github/data/mucut_validation.npz',
         r100=r100, r1=r1, r10=r10, r30=r30,
         res100=res100, res1=res1, res10=res10, res30=res30)

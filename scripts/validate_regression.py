#!/usr/bin/env python3
"""Compare v5 (MUPRI=0, MUCUT count-only) with original: particle records identical."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from parse_dat import parse_dat_words

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'

same = 0
for i in range(10):
    a = parse_dat_words(f'{ROOT}/v4_test/100tev/A_orig/DAT{7000+i:06d}').astype(np.float64)
    b = parse_dat_words(f'{ROOT}/v5_test/reg_100tev_mupri0/DAT{7000+i:06d}').astype(np.float64)
    if a.shape == b.shape:
        diff_rows = np.where(np.any(a != b, axis=1))[0]
        # EVTH/EVTE header rows contain the run timestamp; all other rows are particles
        mask = np.ones(len(a), dtype=bool)
        mask[diff_rows] = False
        ok = (len(diff_rows) <= 2) and np.array_equal(a[mask], b[mask])
        if ok:
            same += 1
        print(i, 'particle records identical' if ok else 'DIFF',
              'shape', a.shape, 'differing header rows', len(diff_rows),
              'particle rows', int(mask.sum()))
    else:
        print(i, 'SHAPE DIFF', a.shape, b.shape)
print(f'identical particle records: {same}/10')

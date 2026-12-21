#!/usr/bin/env python3
"""Summarize v5 MUCUT runs (time, processed energy, output/scratch disk usage).

Usage: python analyze_v5.py <corsika_workdir>
Reads v5_test/s1pev_n700, s10pev_n12600, s30pev_n34600, 100tev and writes
results/v5_summary.json.
"""
import glob, os, re, sys, json
import numpy as np

BLOCK_MB = 4 * 47 * 25000 * 2 / 1e6  # 9.4 MB per stack-file record

def run_stats(d, E0):
    ts, frac, blocks, shifts, dat, log = [], [], [], [], [], []
    trig = 0
    for out in sorted(glob.glob(d + '/RUN*.out')):
        s = open(out, errors='ignore').read()
        if 'END OF RUN' not in s:
            continue
        m = re.search(r'TOTAL TIME USED\s*=\s*([\d.]+)', s)
        if m:
            ts.append(float(m.group(1)))
        if 'SHOWER TERMINATED' in s:
            trig += 1
        last = [l for l in s.splitlines() if 'MUCUT-MUON:' in l]
        if last:
            mm = re.search(r'ELEFT=\s*(\S+)', last[-1])
            if mm:
                frac.append(1 - float(mm.group(1)) / E0)
        m = re.search(r'(\d+)\s+BLOCKS MAXIMUM STACK FILE SIZE', s)
        blocks.append(int(m.group(1)) if m else 0)
        m = re.search(r'(\d+)\s+SHIFTS TO EXTERNAL STACK', s)
        shifts.append(int(m.group(1)) if m else 0)
        run = int(re.search(r'RUN(\d+)\.out', out).group(1))
        dp = f'{d}/DAT{run:06d}'
        dat.append(os.path.getsize(dp) if os.path.exists(dp) else 0)
        log.append(os.path.getsize(out))
    ts = np.array(ts); frac = np.array(frac); blocks = np.array(blocks)
    dat = np.array(dat) / 1e6; log = np.array(log) / 1e6
    return {
        'n': len(ts), 'trigger': trig,
        'time_mean_s': float(ts.mean()), 'time_median_s': float(np.median(ts)),
        'time_std_s': float(ts.std()), 'time_p95_s': float(np.percentile(ts, 95)),
        'processed_energy_mean': float(frac.mean()) if len(frac) else None,
        'processed_energy_median': float(np.median(frac)) if len(frac) else None,
        'dat_mean_MB': float(dat.mean()), 'dat_median_MB': float(np.median(dat)),
        'dat_max_MB': float(dat.max()), 'log_mean_MB': float(log.mean()),
        'stack_MB_mean': float(blocks.mean() * BLOCK_MB),
        'stack_MB_median': float(np.median(blocks) * BLOCK_MB),
        'stack_MB_max': float(blocks.max() * BLOCK_MB),
    }

if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    out = {}
    for lab, d, E0 in [('1PeV', 's1pev_n700', 1e6), ('10PeV', 's10pev_n12600', 1e7),
                       ('30PeV', 's30pev_n34600', 3e7), ('100TeV', '100tev', 1e5)]:
        out[lab] = run_stats(os.path.join(root, 'v5_test', d), E0)
    json.dump(out, open(os.path.join(root, 'v5_summary.json'), 'w'), indent=2)
    print(json.dumps(out, indent=2))

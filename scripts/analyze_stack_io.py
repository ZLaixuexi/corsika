#!/usr/bin/env python3
"""Parse instrumented stack I/O outputs (INSTR-* lines) and summarize by species."""
import glob, os, re, sys, json
import numpy as np

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
NAMES = ['gamma', 'e+-', 'pi0', 'K0L', 'K0S', 'other']
BPP = 17 * 8  # bytes per particle in stack (MAXLEN+1=17 doubles)

def parse_dir(d):
    rows = []
    for out in sorted(glob.glob(d + '/RUN*.out')):
        s = open(out, errors='ignore').read()
        if 'END OF RUN' not in s:
            continue
        def get(key):
            m = re.search(key + r'\s+([-\d\s]+)', s)
            return np.array([int(x) for x in m.group(1).split()[:6]], dtype=float) if m else None
        wr, rd, dm, mm, left = get('INSTR-WR'), get('INSTR-RD'), get('INSTR-DISKMAX'), get('INSTR-MEMMAX'), get('INSTR-LEFT')
        if wr is None:
            continue
        m = re.search(r'(\d+)\s+BLOCKS MAXIMUM STACK FILE SIZE', s); blk = int(m.group(1)) if m else 0
        m = re.search(r'(\d+)\s+SHIFTS TO EXTERNAL STACK', s); sh = int(m.group(1)) if m else 0
        m = re.search(r'TOTAL TIME USED\s*=\s*([\d.]+)', s); tt = float(m.group(1)) if m else None
        rows.append({'wr': wr, 'rd': rd, 'dm': dm, 'mm': mm, 'left': left,
                     'blocks': blk, 'shifts': sh, 'time': tt})
    return rows

def summarize(rows):
    if not rows:
        return None
    out = {'n': len(rows)}
    for key in ['wr', 'rd', 'dm', 'mm', 'left']:
        a = np.array([r[key] for r in rows])
        out[key + '_mean'] = {n: float(a[:, i].mean()) for i, n in enumerate(NAMES)}
        out[key + '_mean_total'] = float(a.sum(axis=1).mean())
        out[key + '_mean_bytes'] = {n: float(a[:, i].mean() * BPP) for i, n in enumerate(NAMES)}
        out[key + '_mean_total_bytes'] = float(a.sum(axis=1).mean() * BPP)
    out['blocks_mean'] = float(np.mean([r['blocks'] for r in rows]))
    out['shifts_mean'] = float(np.mean([r['shifts'] for r in rows]))
    out['time_mean'] = float(np.mean([r['time'] for r in rows if r['time'] is not None]))
    return out

if __name__ == '__main__':
    dirs = {
        '1PeV_m2': 'instr_1pev_m2', '1PeV_m0': 'instr_1pev_m0',
        '10PeV_m2': 'instr_10pev_m2', '10PeV_m0': 'instr_10pev_m0',
        '30PeV_m2': 'instr_30pev_m2', '30PeV_m0': 'instr_30pev_m0',
        '100TeV_m2': 'instr_100tev_m2', '100TeV_m0': 'instr_100tev_m0',
    }
    res = {}
    for lab, d in dirs.items():
        res[lab] = summarize(parse_dir(os.path.join(ROOT, 'v5_test', d)))
    json.dump(res, open(os.path.join(ROOT, 'corsika-v5-github/results/stack_io_summary.json'), 'w'), indent=2)
    for lab in ['10PeV_m2', '10PeV_m0', '30PeV_m2', '30PeV_m0']:
        r = res[lab]
        print(lab, 'n=', r['n'], 'WR', r['wr_mean_total'], 'RD', r['rd_mean_total'], 'LEFT', r['left_mean_total'])
        print('  WR species:', {k: round(v) for k, v in r['wr_mean'].items()})
        print('  MEM max:', {k: round(v, 1) for k, v in r['mm_mean'].items()})
        print('  DISK max:', {k: round(v, 1) for k, v in r['dm_mean'].items()})

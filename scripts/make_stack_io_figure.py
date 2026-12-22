#!/usr/bin/env python3
"""Figure: delayed-EM deferred-stack read/write and memory occupancy (30 PeV)."""
import os, sys, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

FP = '/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc'
font_manager.fontManager.addfont(FP)
plt.rcParams['font.family'] = font_manager.FontProperties(fname=FP).get_name()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['axes.edgecolor'] = '#666666'
plt.rcParams['axes.linewidth'] = 0.8

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(ROOT, 'corsika-v5-github', 'figures')
res = json.load(open(os.path.join(ROOT, 'corsika-v5-github/results/stack_io_summary.json')))
NAMES = ['gamma', 'e+-', 'pi0', 'K0L', 'K0S', 'other']
LABELS = [r'$\gamma$', r'$e^\pm$', r'$\pi^0$', r'$K^0_L$', r'$K^0_S$', '其他']
COLORS = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']
BPP = 17 * 8
S = res['30PeV_m2']; O = res['30PeV_m0']

fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.6), dpi=150)
# (a) write bytes stacked
ax = axes[0, 0]
x = np.arange(2); bottom = np.zeros(2)
vals = np.array([[S['def_write'][n] for n in NAMES],
                 [O['main_write'][n] for n in NAMES]]) * BPP / 1e6
for i, (n, lab, col) in enumerate(zip(NAMES, LABELS, COLORS)):
    ax.bar(x, vals[:, i], 0.55, bottom=bottom, color=col, label=lab,
           edgecolor='white', linewidth=1.2, zorder=3)
    bottom += vals[:, i]
ax.set_xticks(x); ax.set_xticklabels(['MUPRI=2\n(延迟栈)', 'MUPRI=0\n(主栈)'])
ax.set_ylabel('每事例写入临时栈的数据量 (MB)', fontsize=9)
ax.set_title('(a) 临时栈写入量（30 PeV，按粒子种类）', fontsize=10)
ax.grid(axis='y', alpha=0.25, zorder=0)
for i, tot in enumerate(bottom):
    ax.text(i, tot*1.02, f'{tot:.2f} MB', ha='center', va='bottom', fontsize=8.5)
ax.set_ylim(0, max(bottom)*1.18)
ax.legend(fontsize=7.5, ncol=3, frameon=False, loc='upper right')

# (b) read vs unread total
ax = axes[0, 1]
rd = np.array([S['def_read_total'], O['main_read_total']]) * BPP / 1e6
left = np.array([S['def_left_total'], O['main_left_total']]) * BPP / 1e6
ax.bar(x - 0.18, rd, 0.34, color='#257de0', label='读回', zorder=3)
ax.bar(x + 0.18, left, 0.34, color='#f47230', label='未读回（提前终止丢弃）', zorder=3)
ax.set_xticks(x); ax.set_xticklabels(['MUPRI=2\n(延迟栈)', 'MUPRI=0\n(主栈)'])
ax.set_ylabel('每事例数据量 (MB)', fontsize=9)
ax.set_title('(b) 临时栈读回量与未读回量（30 PeV）', fontsize=10)
ax.grid(axis='y', alpha=0.25, zorder=0)
for i in range(2):
    ax.text(i-0.18, rd[i]+0.2, f'{rd[i]:.2f}', ha='center', va='bottom', fontsize=8)
    ax.text(i+0.18, left[i]+0.2, f'{left[i]:.2f}', ha='center', va='bottom', fontsize=8)
ax.set_ylim(0, max(rd.max(), left.max())*1.25)
ax.legend(fontsize=8, frameon=False, loc='upper right')

# (c) max local stack memory occupancy by species
ax = axes[1, 0]
w = 0.36; x6 = np.arange(6)
m2 = [S['def_mem'][n] for n in NAMES]
m0 = [O['main_mem'][n] for n in NAMES]
ax.bar(x6 - w/2, m2, w, color='#257de0', label='MUPRI=2 延迟栈', zorder=3)
ax.bar(x6 + w/2, m0, w, color='#f47230', label='MUPRI=0 主栈', zorder=3)
ax.set_xticks(x6); ax.set_xticklabels(LABELS)
ax.set_ylabel('本地栈最大同时驻留粒子数', fontsize=9)
ax.set_title('(c) 本地栈内存峰值（30 PeV）', fontsize=10)
ax.grid(axis='y', alpha=0.25, zorder=0)
ax.legend(fontsize=8, frameon=False, loc='upper left')

# (d) max scratch file occupancy by species
ax = axes[1, 1]
m2 = [S['def_disk'][n] for n in NAMES]
m0 = [O['main_disk'][n] for n in NAMES]
ax.bar(x6 - w/2, m2, w, color='#257de0', label='MUPRI=2 延迟栈', zorder=3)
ax.bar(x6 + w/2, m0, w, color='#f47230', label='MUPRI=0 主栈', zorder=3)
ax.set_xticks(x6); ax.set_xticklabels(LABELS)
ax.set_ylabel('临时栈文件最大驻留粒子数', fontsize=9)
ax.set_title('(d) 临时栈文件占用峰值（30 PeV）', fontsize=10)
ax.grid(axis='y', alpha=0.25, zorder=0)
ax.legend(fontsize=8, frameon=False, loc='upper right')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig7_stack_io.png'))
print('written', os.path.join(OUT, 'fig7_stack_io.png'))

#!/usr/bin/env python3
"""Generate figures for the v5 vs original article."""
import os, sys, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

FP = '/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc'
font_manager.fontManager.addfont(FP)
plt.rcParams['font.family'] = font_manager.FontProperties(fname=FP).get_name()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['axes.edgecolor'] = '#666666'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['xtick.color'] = '#333333'
plt.rcParams['ytick.color'] = '#333333'
plt.rcParams['text.color'] = '#191919'

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(ROOT, 'corsika-v5-github', 'figures')
os.makedirs(OUT, exist_ok=True)
C_ORIG = '#257de0'   # categorical slot 1: blue
C_V5 = '#f47230'     # categorical slot 2: orange
C_3 = '#00b894'      # categorical slot 3: aqua

summary = json.load(open(os.path.join(ROOT, 'v5_test/analysis/v5_vs_orig_summary.json')))

# ---------- Figure 1: runtime comparison ----------
energies = ['1 PeV', '10 PeV', '30 PeV']
orig_t = [429.4, 4069.7, 11515.2]
v5_t = [summary['1PeV']['time_mean'], summary['10PeV']['time_mean'], summary['30PeV']['time_mean']]
save = [(1 - v/o) * 100 for v, o in zip(v5_t, orig_t)]

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=150,
                         gridspec_kw={'width_ratios': [2.2, 1.0]})
ax = axes[0]
x = np.arange(len(energies)); w = 0.34
b1 = ax.bar(x - w/2, orig_t, w, color=C_ORIG, label='原版完整簇射', zorder=3)
b2 = ax.bar(x + w/2, v5_t, w, color=C_V5, label='v5 (MUPRI=2 + MUCUT)', zorder=3)
ax.set_yscale('log')
ax.set_ylim(10, 30000)
ax.set_xticks(x); ax.set_xticklabels(energies)
ax.set_ylabel('每事例平均耗时 (s，对数轴)')
ax.set_title('(a) 1/10/30 PeV 质子（各 100 事例）', fontsize=10.5)
ax.grid(axis='y', which='both', alpha=0.25, zorder=0)
for i in range(len(x)):
    ax.text(x[i]-w/2, orig_t[i]*1.12, f'{orig_t[i]:.1f}', ha='center', va='bottom', fontsize=8.5)
    ax.text(x[i]+w/2, v5_t[i]*1.12, f'{v5_t[i]:.1f}', ha='center', va='bottom', fontsize=8.5)
    ax.text(x[i]+w/2, v5_t[i]*1.55, f'省 {save[i]:.1f}%', ha='center', va='bottom', fontsize=8.5, color='#191919',
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.8))
ax.legend(fontsize=8.5, frameon=False, loc='upper left')

ax = axes[1]
o100 = 42.8; v100 = summary['100TeV']['time_mean']
ax.bar([0, 1], [o100, v100], 0.55, color=[C_ORIG, C_V5], zorder=3)
ax.set_xticks([0, 1]); ax.set_xticklabels(['原版', 'v5'])
ax.set_ylim(0, 55)
ax.set_ylabel('每事例平均耗时 (s)')
ax.set_title('(b) 100 TeV 完整簇射（各 200 事例）', fontsize=10.5)
ax.grid(axis='y', alpha=0.25, zorder=0)
ax.text(0, o100+1.0, f'{o100:.1f}', ha='center', va='bottom', fontsize=8.5)
ax.text(1, v100+1.0, f'{v100:.1f}', ha='center', va='bottom', fontsize=8.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig1_runtime.png'))
plt.close(fig)

# ---------- Figure 2: disk usage ----------
labels = ['1 PeV', '10 PeV', '30 PeV', '100 TeV']
orig_dat = [53.0, 684.0, 2400.0, 5.0]
v5_dat = [summary[k]['dat_mean_MB'] for k in ['1PeV', '10PeV', '30PeV', '100TeV']]
ratio = [o/v for o, v in zip(orig_dat, v5_dat)]

fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=150)
x = np.arange(len(labels)); w = 0.34
ax.bar(x - w/2, orig_dat, w, color=C_ORIG, label='原版完整簇射 DAT', zorder=3)
ax.bar(x + w/2, v5_dat, w, color=C_V5, label='v5 DAT (平均)', zorder=3)
ax.set_yscale('log')
ax.set_ylim(1, 8000)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel('单事例 DAT 大小 (MB，对数轴)')
ax.set_title('单事例 DAT 文件大小对比（原版完整簇射 vs v5）', fontsize=11)
ax.grid(axis='y', which='both', alpha=0.25, zorder=0)
for i in range(len(x)):
    ax.text(x[i]-w/2, orig_dat[i]*1.12, f'{orig_dat[i]:g}', ha='center', va='bottom', fontsize=8)
    ax.text(x[i]+w/2, v5_dat[i]*1.12, f'{v5_dat[i]:.1f}', ha='center', va='bottom', fontsize=8)
    ax.text(x[i]+w/2, max(orig_dat[i], v5_dat[i])*1.55, f'缩小 {ratio[i]:.1f}×', ha='center', va='bottom', fontsize=8.5,
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.8))
ax.legend(fontsize=8.5, frameon=False, loc='upper left')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig2_disk.png'))
plt.close(fig)

# ---------- Figure 3: 100 TeV validation distributions ----------
z = np.load(os.path.join(ROOT, 'corsika-v5-github/data/validation_100tev_counts.npz'))
A, B = z['orig'], z['v5']
from scipy import stats
fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.6), dpi=150)
specs = [
    ('$N_\\mu$（全部 $\\mu$）', 0, 'linear'),
    ('$N_\\mu$（$E_{\\rm kin}\\geq1$ GeV）', 1, 'linear'),
    ('$N_{\\rm em}=N_\\gamma+N_{e^\\pm}$', 2, 'log'),
]
for ax, (title, col, scale) in zip(axes, specs):
    xa, xb = A[:, col].astype(float), B[:, col].astype(float)
    if scale == 'log':
        lo = max(min(xa.min(), xb.min()), 1) * 0.8
        hi = max(xa.max(), xb.max()) * 1.2
        bins = np.logspace(np.log10(lo), np.log10(hi), 35)
        ax.set_xscale('log')
    else:
        lo = min(xa.min(), xb.min()); hi = max(xa.max(), xb.max())
        bins = np.linspace(lo, hi, 35)
    ax.hist(xa, bins=bins, histtype='step', lw=1.7, color=C_ORIG, label='原版')
    ax.hist(xb, bins=bins, histtype='step', lw=1.7, color=C_V5, label='v5', ls='--')
    ks = stats.ks_2samp(xa, xb)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel('每事例粒子数', fontsize=9)
    ax.set_ylabel('事例数（共 200）', fontsize=9)
    ax.grid(alpha=0.22)
    ax.text(0.03, 0.95, f'KS p = {ks.pvalue:.3f}', transform=ax.transAxes,
            fontsize=8.5, va='top')
    ax.legend(fontsize=8, frameon=False, loc='upper right')
fig.suptitle('100 TeV 质子完整簇射：原版 vs v5（MUPRI=2，各 200 事例）', fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(os.path.join(OUT, 'fig3_validation_100tev.png'))
plt.close(fig)

# ---------- Figure 4: cumulative muon count vs CPU time ----------
zc = np.load(os.path.join(ROOT, 'corsika-v5-github/data/muon_curves.npz'))
fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=150)
colors = {'1PeV': C_ORIG, '10PeV': C_V5, '30PeV': C_3}
labels_c = {'1PeV': '1 PeV, N=700', '10PeV': '10 PeV, N=12600', '30PeV': '30 PeV, N=34600'}
for lab in ['1PeV', '10PeV', '30PeV']:
    t = zc[f'{lab}_t']; q16 = zc[f'{lab}_q16']; q50 = zc[f'{lab}_q50']; q84 = zc[f'{lab}_q84']
    tend = summary[lab]['time_p95']
    m = t <= tend
    t, q16, q50, q84 = t[m], q16[m], q50[m], q84[m]
    ax.plot(t, q50, color=colors[lab], lw=2.0, label=labels_c[lab])
    ax.fill_between(t, q16, q84, color=colors[lab], alpha=0.16, lw=0)
    # direct label near the end of the curve
    ax.annotate(labels_c[lab], xy=(t[-1], q50[-1]), xytext=(6, 0),
                textcoords='offset points', fontsize=8.5, color='#191919', va='center')
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlim(1e-2, 5000)
ax.set_ylim(1, 1e5)
ax.set_xlabel('模拟耗时（s，相对首个计数 μ 子）', fontsize=10)
ax.set_ylabel('累计到达首观测层的 μ 数（$E_{\\rm kin}\\geq1$ GeV）', fontsize=10)
ax.set_title('v5 累计 μ 子数随模拟时间的变化（各 100 事例，中位与 16–84% 分位）', fontsize=10.5)
ax.grid(alpha=0.25, which='both')
ax.legend(fontsize=8.5, frameon=False, loc='lower right')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig4_muon_time.png'))
plt.close(fig)
print('figures written to', OUT)

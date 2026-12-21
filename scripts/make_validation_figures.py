#!/usr/bin/env python3
"""Figures validating MUCUT counting/logs and MUPRI=2 full-shower physics."""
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
os.makedirs(OUT, exist_ok=True)
C_ORIG = '#257de0'
C_V5 = '#f47230'
C_3 = '#00b894'

# ---------- Figure 5: MUCUT log vs independent DAT parse ----------
z = np.load(os.path.join(ROOT, 'corsika-v5-github/data/mucut_validation.npz'))
r100, r1 = z['r100'], z['r1']
fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), dpi=150)

ax = axes[0]
ax.scatter(r100[:, 1], r100[:, 2], s=14, color=C_ORIG, alpha=0.55,
           edgecolors='none', label='100 TeV（200 事例）')
ax.scatter(r1[:, 1], r1[:, 2], s=14, color=C_V5, alpha=0.55,
           edgecolors='none', label='1 PeV（100 事例）')
lo, hi = 500, 2100
ax.plot([lo, hi], [lo, hi], color='#666666', lw=1.0, ls='--', zorder=0)
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.set_xlabel('DAT 独立统计的首观测层 μ 数', fontsize=9)
ax.set_ylabel('MUCUT-WRITTEN 日志行数', fontsize=9)
ax.set_title('(a) 全部首观测层 μ：日志 vs DAT', fontsize=10)
ax.grid(alpha=0.22)
ax.legend(fontsize=7.5, frameon=False, loc='lower right')
ax.text(0.05, 0.93, '300/300 事例\n完全一致', transform=ax.transAxes,
        fontsize=8.5, va='top', color='#191919')

ax = axes[1]
ax.scatter(r100[:, 3], r100[:, 4], s=14, color=C_ORIG, alpha=0.55,
           edgecolors='none', label='100 TeV')
ax.scatter(r1[:, 3], r1[:, 4], s=14, color=C_V5, alpha=0.55,
           edgecolors='none', label='1 PeV')
lo, hi = 600, 1600
ax.plot([lo, hi], [lo, hi], color='#666666', lw=1.0, ls='--', zorder=0)
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.set_xlabel('DAT 中 $E_{\\mathrm{kin}}\\geq1$ GeV 的 μ 数', fontsize=9)
ax.set_ylabel('MUCUT-MUON 计数（最终 K）', fontsize=9)
ax.set_title('(b) 阈值以上 μ：计数 vs DAT', fontsize=10)
ax.grid(alpha=0.22)
ax.text(0.05, 0.93, '100 TeV：$K=N_{\\mathrm{DAT}}$\n1 PeV：$K=700$\n差异均为 0',
        transform=ax.transAxes, fontsize=8.2, va='top', color='#191919')

ax = axes[2]
res = z['res100']
res = np.maximum(res, z['res1'])
# normalised to half of the printed rounding resolution
half = np.array([5e-4, 5e-5, 5e-5, 5e-5])
ratio = res / half
names = ['$\\Delta E$', '$\\Delta X$', '$\\Delta Y$', '$\\Delta T$']
bars = ax.bar(range(4), ratio, color=C_3, width=0.55, zorder=3)
ax.axhline(1.0, color='#666666', lw=1.0, ls='--')
ax.set_xticks(range(4)); ax.set_xticklabels(names)
ax.set_ylim(0, 1.35)
ax.set_ylabel('最大残差 / 日志舍入半宽', fontsize=9)
ax.set_title('(c) 逐 μ 残差（仅日志格式化舍入）', fontsize=10)
ax.grid(axis='y', alpha=0.22, zorder=0)
for b, v in zip(bars, ratio):
    ax.text(b.get_x()+b.get_width()/2, v+0.03, f'{v:.2f}', ha='center', va='bottom', fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'fig5_mucut_validation.png'))
plt.close(fig)

# ---------- Figure 6: 1 PeV full-shower validation ----------
# counts computed from DAT by scripts/validate_full_1pev.py
f = os.path.join(ROOT, 'corsika-v5-github/data/validation_1pev_counts.npz')
if os.path.exists(f):
    from scipy import stats
    z = np.load(f)
    A, B = z['orig'], z['v5']
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 3.6), dpi=150)
    specs = [
        ('$N_\\mu$（全部 $\\mu$）', 0, 'linear'),
        ('$N_\\mu$（$E_{\\mathrm{kin}}\\geq1$ GeV）', 1, 'linear'),
        ('$N_{\\mathrm{em}}=N_\\gamma+N_{e^\\pm}$', 2, 'log'),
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
        ax.set_ylabel('事例数（共 100）', fontsize=9)
        ax.grid(alpha=0.22)
        ax.text(0.03, 0.95, f'KS p = {ks.pvalue:.3f}', transform=ax.transAxes,
                fontsize=8.5, va='top')
        ax.legend(fontsize=8, frameon=False, loc='upper right')
    fig.suptitle('1 PeV 质子完整簇射：原版 vs v5（MUPRI=2，各 100 事例）', fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(OUT, 'fig6_validation_1pev.png'))
    plt.close(fig)
    print('fig6 written')
else:
    print('1 PeV validation counts not found yet')
print('validation figures written')

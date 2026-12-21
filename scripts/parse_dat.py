#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""直接解析 CORSIKA DAT(非 thinning)观测层粒子
布局: Fortran 无格式记录; 粒子记录 payload = 273 字子块 × N
      每子块 = 39 粒子 × 7 字: [0]码(1000*id+10*代+层) [1]Px [2]Py [3]Pz [4]x(cm) [5]y(cm) [6]t
"""
import numpy as np

MASS = {  # GeV, CORSIKA 粒子 ID -> 静质量
    1: 0.0, 2: 0.000511, 3: 0.000511, 5: 0.105658, 6: 0.105658,
    7: 0.13498, 8: 0.938272, 9: 0.938272, 10: 0.4977, 11: 0.939565,
    12: 0.939565, 13: 0.493677, 14: 0.938272, 15: 0.13957, 16: 0.4977,
    17: 0.54745, 18: 0.95778, 19: 0.7685, 20: 0.782, 21: 1.0194,
    22: 1.18937, 23: 1.32131, 24: 0.7758, 25: 0.939565, 26: 0.5488,
    27: 0.95778, 28: 1.11568, 29: 1.19745, 30: 1.32171, 31: 1.67245,
    32: 1.11568, 33: 1.19745, 34: 1.32171, 35: 1.67245, 36: 1.8698,
    37: 2.0604, 38: 1.877, 39: 2.5203, 40: 1.877, 41: 1.8698,
    49: 0.7758, 50: 0.7758, 51: 1.0194, 52: 1.0194, 53: 1.32131,
    54: 1.32131, 55: 1.8698, 56: 1.8698, 57: 2.0604, 58: 2.0604,
    59: 2.5203, 60: 2.5203,
}
MUADD_IDS = {75, 76, 85, 86, 95, 96}  # 附加 μ 信息记录(crs2root 口径)


def parse_dat_words(path):
    """返回文件里全部 7 字粒子记录(原始 float32,含 MUADD 附加记录、空槽)

    头块(RUNH/EVTH/EVTE/...)只占 273 字的单个子块,但会与粒子子块
    共用同一条 Fortran 记录,因此必须在 *子块* 级别跳过头块,
    不能跳过整条记录(否则会丢掉紧跟在 RUNH 之后的粒子)。
    """
    raw = np.fromfile(path, dtype=np.uint8)
    pos = 0
    blocks = []
    total = len(raw)
    while pos + 8 <= total:
        n = int(np.frombuffer(raw[pos:pos + 4], dtype='<u4')[0])
        if n == 0 or n > total:
            break
        end = pos + 4 + n
        if end + 4 > total:
            break
        payload = raw[pos + 4:end]
        pos = end + 4
        if len(payload) % (273 * 4) != 0:
            continue
        nsub = len(payload) // (273 * 4)
        subs = np.frombuffer(payload, dtype='<f4').reshape(nsub, 273)
        keep = []
        for s in subs:
            first = s[:4].tobytes()      # 子块首字的 4 字节
            if all(65 <= c <= 90 or 97 <= c <= 122 for c in first):
                continue                 # 头块,跳过这一个子块
            keep.append(s)
        if keep:
            blocks.append(np.stack(keep).reshape(-1, 39, 7))
    if not blocks:
        return np.zeros((0, 7), dtype='<f4')
    return np.concatenate(blocks, axis=0).reshape(-1, 7)


def parse(path):
    w = parse_dat_words(path).astype(np.float64)
    code = np.abs(w[:, 0])
    # 编码: 1000*id + 10*代 + 层,必须整除(不能用 round,否则高代 μ 会被误分类)
    pid = (code // 1000).astype(np.int64)
    # 只保留合法粒子码,排除 MUADD 附加信息记录
    ok = (pid >= 1) & (pid <= 60) & np.isin(pid, list(MASS.keys()))
    ok &= ~np.isin(pid, list(MUADD_IDS))
    px, py, pz = w[ok, 1], w[ok, 2], w[ok, 3]
    mass = np.array([MASS[i] for i in pid[ok]])
    p2 = px ** 2 + py ** 2 + pz ** 2
    ekin = np.sqrt(p2 + mass ** 2) - mass
    return dict(pid=pid[ok], ekin=ekin, x=w[ok, 4], y=w[ok, 5],
                t=w[ok, 6], mass=mass)


if __name__ == "__main__":
    for tag, path in [("A", "A_orig/DAT000008"), ("C", "C_prior/DAT000008")]:
        d = parse(path)
        n = len(d["pid"])
        print(f"[{tag}] n={n}")
        for name, ids in [("gamma", [1]), ("e", [2, 3]), ("mu", [5, 6]),
                          ("had", [8, 9, 11, 12, 14, 15, 16, 17])]:
            m = np.isin(d["pid"], ids)
            print(f"   {name:6s} {m.sum():9d}", end="")
            if name == "mu":
                print(f"   |  mu>=1GeV: {(m & (d['ekin'] >= 1.0)).sum()}", end="")
            print()
        print(f"   ekin: min={d['ekin'].min():.4g} max={d['ekin'].max():.4g}")
        r = np.sqrt(d["x"] ** 2 + d["y"] ** 2)
        print(f"   r(cm): p50={np.median(r):.2f} p95={np.percentile(r,95):.1f} "
              f"max={r.max():.2e}")

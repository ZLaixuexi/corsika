# CORSIKA 7.7550 v5 修改说明与对比结果

本仓库只包含相对原始 CORSIKA 7.7550 的修改内容、实现步骤与逻辑说明，以及 v5 与原版的对比结果和文章。

## 目录结构

- `patches/corsika.F.diff`：`src/corsika.F` 的修改补丁
- `patches/corsika.h.diff`：`src/corsika.h` 的修改补丁
- `docs/steps_and_logic.md`：修改步骤、代码位置与算法逻辑
- `article/corsika_v5_vs_original.tex` / `.pdf`：中文对比文章
- `results/`：对比结果汇总（JSON/CSV/图）
- `scripts/`：结果分析脚本

## 功能概述

原始 CORSIKA 7.7550 没有 `MUCUT` 和 `MUPRI` 输入卡，事例总是完整模拟。v5 新增：

1. `MUCUT n E m`：在首个观测层对实际到达的 μ 子逐个计数；`m=0` 只计数不终止，`m=1` 计数并在达到阈值后提前终止。
2. `MUPRI 0/1/2`：反应产物处理优先级；`MUPRI=2` 将 γ、e±、π0、K0L、K0S 作为延迟电磁类最后处理。
3. 逐 μ 日志 `MUCUT-MUON` / `MUCUT-WRITTEN`，便于与 `DAT` 文件逐条核对。

## 应用补丁

在原始 CORSIKA 7.7550 源码根目录执行：

```bash
patch -p1 < patches/corsika.F.diff
patch -p1 < patches/corsika.h.diff
```

然后按 CORSIKA 原有方式重新编译。

## 典型输入卡

```text
MUPRI    2
MUCUT    700  1.0  1
```

- `MUCUT 0 0.0` 或 `MUCUT 0 0 0`：关闭功能。
- `MUPRI 0`：恢复原版自然处理顺序。
- 模式 1 终止后输出的是截断簇射，需要完整簇射信息时请使用模式 0 或关闭 `MUCUT`。

## 结果

详细结果见 `results/` 和 `article/`。主要结果（1/10/30 PeV 质子各 100 事例，`MUPRI 2` + `MUCUT n 1.0 1`）：

| 能量 | 阈值 N | 原版完整簇射平均耗时 (s) | v5 平均耗时 (s) | 平均节省 | v5 DAT 平均 (MB) |
|---|---:|---:|---:|---:|---:|
| 1 PeV | 700 | 429.4 | 21.8 | 94.9% | 2.8 |
| 10 PeV | 12600 | 4069.7 | 541.2 | 86.7% | 95.8 |
| 30 PeV | 34600 | 11515.2 | 1644.6 | 85.7% | 339.5 |
| 100 TeV | 99999（不触发） | 42.8 | 42.6 | — | 4.6 |

100 TeV 完整簇射（各 200 事例）与原版的粒子数分布 KS 检验 p 值均大于 0.39。

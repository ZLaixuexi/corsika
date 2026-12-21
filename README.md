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

结果与文章会随补充模拟完成更新。

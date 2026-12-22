# CORSIKA 7.7550 v5 修改说明与对比结果

本仓库只包含相对原始 CORSIKA 7.7550 的修改内容、实现步骤与逻辑说明，以及 v5 与原版的对比结果和文章。

## 目录结构

- `patches/corsika.F.diff`：`src/corsika.F` 的修改补丁
- `patches/corsika.h.diff`：`src/corsika.h` 的修改补丁
- `docs/steps_and_logic.md`：修改步骤、代码位置与算法逻辑
- `article/corsika_v5_vs_original.tex` / `.pdf`：中文对比文章
- `results/`：对比结果汇总（JSON/CSV/图）
- `scripts/`：结果分析脚本
- `figures/`：文章中的 6 张图
- `dist/corsika-77550-v5-src.tar.gz`：v5 源码压缩包（源码、补丁、示例输入卡、预编译二进制和包内 README）

## 功能概述

原始 CORSIKA 7.7550 没有 `MUCUT` 和 `MUPRI` 输入卡，事例总是完整模拟。v5 新增：

1. `MUCUT n E m`：在观测面对实际到达的 μ 子逐个计数；`m=0` 只计数不终止，`m=1` 计数并在达到阈值后提前终止。
2. `MUPRI 0/1/2`：反应产物处理优先级；`MUPRI=2` 使用独立延迟栈把 γ、e±、π0、K0L、K0S 作为延迟电磁类，在所有非延迟粒子之后处理。
3. 逐 μ 日志 `MUCUT-MUON` / `MUCUT-WRITTEN`，便于与 `DAT` 文件逐条核对。


## 使用 v5 压缩包

下载 `dist/corsika-77550-v5-src.tar.gz` 并解压：

```bash
tar -xzf corsika-77550-v5-src.tar.gz
cd corsika-77550-v5-src
cat README.md
```

压缩包内包含：

- `src/corsika.F`、`src/corsika.h`、`src/corsikacompilefile.f`：v5 修改后的源码；
- `patches/`：相对原始 CORSIKA 7.7550 的补丁；
- `bin/corsika`：Linux x86_64 预编译二进制（可选）；
- `examples/RUN_example.inp`、`examples/sbatch_example.sh`：示例输入卡和 Slurm 脚本；
- `README.md`：详细构建与运行说明。

### 方法一：替换源码重新编译

1. 准备原始 CORSIKA 7.7550 发布包并解压；
2. 用压缩包中的 `src/corsika.F` 和 `src/corsika.h` 覆盖原始源码 `src/` 下同名文件（或使用 `patches/` 中的补丁）；
3. 在原始 CORSIKA 根目录执行 `make -j`，重新生成 `src/corsika`；
4. 将 `src/corsika` 和原始 CORSIKA 的表文件（`EGSDAT6_*`、`tables.dat`、大气表等）放入运行目录，用示例输入卡运行。

### 方法二：直接使用预编译二进制

将 `bin/corsika` 和原始 CORSIKA 表文件放入运行目录：

```bash
./corsika < RUN_example.inp > RUN_example.out 2>&1
```

### 输入卡示例

```text
MUPRI    2
MUCUT    700  1.0  1
```

- `MUCUT n E 1`：在观测面计数动能 ≥ E GeV 的 μ 子，达到 n 个时提前终止；
- `MUCUT n E 0`：只计数、不终止；
- `MUCUT 0 0 0`：关闭 `MUCUT`；
- `MUPRI 0/1/2`：原版顺序 / μ→π±→强子→其他 / μ→π±→其他→延迟电磁类；
- 模式 1 输出为截断簇射，需要完整簇射时请使用模式 0 或关闭 `MUCUT`。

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

| 能量 | 阈值 N | 原版完整簇射平均耗时 (s) | v5 平均耗时 (s) | 平均节省 |
|---|---:|---:|---:|---:|
| 1 PeV | 700 | 429.4 | 0.36 | 99.9% |
| 10 PeV | 12600 | 4069.7 | 9.08 | 99.8% |
| 30 PeV | 34600 | 11515.2 | 37.11（中位 24.0） | 99.7% |
| 100 TeV | 99999（不触发） | 42.8 | 42.80 | — |

100 TeV 完整簇射（各 200 事例）与原版的粒子数分布 KS 检验 p 值均大于 0.79；1 PeV 完整簇射（各 100 事例）KS p = 0.908。

`MUPRI=2` 使用独立延迟栈：在 1/10/30 PeV 提前终止事例中主栈不溢出，延迟栈写入量分别为 0.33/5.92/16.04 MB 且终止时无需读回；30 PeV 延迟栈写入中 π0 占 62.7%、e± 占 23.0%、γ 占 8.6%。详见 `results/stack_io_summary.json` 和文章 6.2 节。

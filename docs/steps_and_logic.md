# v5 修改步骤与逻辑说明

基准：原始 CORSIKA 7.7550 发布版（无 `MUCUT`、无 `MUPRI`）。只修改 `src/corsika.F` 和 `src/corsika.h`。

## 1. 多 μ 事例选择 `MUCUT`

### 1.1 公共块与输入卡

- 在 `corsika.h` 中新增 `__MUCUTINC__` 公共块 `/CRMUCUT/`，包含：
  - `NMUCUT`：临界 μ 子数；
  - `EMUCUT`：μ 子动能阈值（GeV）；
  - `IPRIOR`：模式，`0=只计数`，`1=计数并提前终止`；
  - `NMUCNT`：实际计数；
  - `LMUFLAG`：达到阈值标志。
- 在 `corsika.F` 的输入卡解析部分新增 `MUCUT n E m`：
  - 第 3 个参数 `m` 可省略，默认 0；
  - `NMUCUT<=0` 或 `EMUCUT<=0` 时关闭功能。

### 1.2 计数位置

在粒子输出子程序 `OUTPT1` 中计数。μ 子到达观测面时由 `MUTRAC` 调用 `OUTPT1`，此时 `LEVL` 为观测面编号（本版本只有一个观测面，`LEVL=1`）。计数条件：

```fortran
LEVL == 1
OUTPAR(0) == 5 或 6          ! μ+ / μ-
(OUTPAR(1)-1)*PAMA(5) >= EMUCUT   ! 动能阈值
```

每满足一次，`NMUCNT = NMUCNT + 1`。模式 1 下当 `NMUCNT >= NMUCUT` 时置 `LMUFLAG=.TRUE.`。

### 1.3 日志与核对

- 每个被计数的 μ 打印一行 `MUCUT-MUON`：累计计数 `K`、动能 `EKIN`、`ICOUNT`、`ELEFT`、`TCPU`。
- 粒子写入数据文件时打印 `MUCUT-WRITTEN`，内容与 `DATAB` 中实际写入的动能、X、Y、T 一致，可与 `DAT` 文件逐条核对。
- 事例结束打印 `MULTI-MUON EVENT`（已终止）或 `MUON COUNTER RESULT`（保留完整事例）。

### 1.4 提前终止

主循环 `AAMAIN` 中：

```fortran
IF ( LMUFLAG ) IRET1 = 1
```

使粒子循环进入 `FINISHSHOWER` 结束事例，剩余粒子栈被丢弃。

## 2. 反应产物处理优先级 `MUPRI`

### 2.1 输入卡与公共块

- 在 `corsika.h` 中新增 `__MUPRIINC__` 公共块 `/CRMUPRI/`，变量 `IMPRIO`。
- 输入卡 `MUPRI 0/1/2`，默认 0；超出 0–2 时回退为 0。

### 2.2 粒子栈顺序

主栈 `STACKI` 是 LIFO（后进先出）：`TSTEND` 经 `TSTOUT` 把反应产物压栈，`FSTACK` 从栈顶取粒子。因此要按目标顺序处理，必须按相反顺序压栈。

- `MUPRI=0`：原版自然顺序。
- `MUPRI=1`：处理顺序 μ → π± → 强子 → 其他；压栈顺序 其他 → 强子 → π± → μ。
- `MUPRI=2`：全局延迟电磁类：
  - 新增一个延迟栈 `STACKD`（独立指针 `MSTACKPD`、独立临时栈文件 `MEXSTD`），只存放延迟电磁类粒子（γ、e±、π0、K0L、K0S）；
  - `TSTOUT` 在 `IMPRIO=2` 时把延迟电磁类粒子送入 `STACKD`，其余粒子（μ、π±、强子、核、中微子等）仍送入主栈 `STACKI`；
  - `FSTACK` 只要主栈（包括主栈的磁盘记录）非空，就一直从主栈取粒子；只有主栈完全为空时，才从延迟栈取粒子；
  - 如果处理延迟粒子时又产生了非延迟粒子（例如 K0S 衰变产生 π+π−），这些新粒子回到主栈，会先于剩余延迟粒子被处理。

  因此 `MUPRI=2` 保证的是**全局顺序**：所有反应产生的 μ、π±、其他粒子全部处理完之后，最后才处理所有延迟电磁类粒子；不会出现“下一批反应的延迟粒子比上一批反应的非延迟粒子更早处理”的情况。

### 2.3 代码位置

- `TSTEND`：根据 `IMPRIO` 对 `STACKINT` 中的次级粒子分类并按类号逆序送入 `TSTOUT`。
- `TSTOUT`：`IMPRIO=2` 时把延迟电磁类送入延迟栈 `STACKD`，其余送入主栈 `STACKI`；两个栈各自有独立的磁盘溢出记录。
- `FSTACK`：优先从主栈（`STACKI` / `MEXST`）取粒子；主栈为空时才从延迟栈（`STACKD` / `MEXSTD`）取粒子。
- `ISTACK`：每个事例开始时同时重置主栈和延迟栈的指针与计数。

## 3. 编译与运行

1. 对原始 CORSIKA 7.7550 应用 `patches/corsika.F.diff`、`patches/corsika.h.diff`；
2. 重新配置/编译；
3. 在输入卡中加入 `MUPRI 2`、`MUCUT n E 1` 等设置。

## 4. 注意事项

- `MUPRI>0` 会改变随机数调用顺序，同一随机种子下逐事例输出不会与原版逐位相同，但统计分布一致。
- 模式 1 输出为截断簇射，不适用于依赖完整簇射全部粒子的分析。

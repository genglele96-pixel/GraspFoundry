# 插装卡滞检测与恢复

实验检验一个问题。给机械臂的孔位估计加入横向偏差后，利用接触力和末端前进量检测卡滞，能否在相同控制步数内提高插装成功率？

任务使用 ManiSkill 3.0.1 的 `PegInsertionSide-v1`。本实验实现了孔位偏差注入、配对试验、三种插入策略和逐步日志。抓取和预插入规划改编自官方 Panda 示例。[上游规划示例](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py)

## 实验设计

- 每个种子确定一个孔位误差方向。将 0、3、6、9 mm 的横向偏差加入控制器所用的孔位估计。真实夹具位置和 ManiSkill 成功判定保持不变。
- 每组种子和偏差先规划一次抓取与预插入。其余策略从同一种子重置并重放完全相同的准备动作。程序核对起点的末端、插销、夹具和关节状态。
- 三种策略共用 CPU PhysX、Panda 关节位置控制和相同的插入阶段步数预算。预算自准备结束计步。每项成功率都以全部分配试验为分母，准备失败单独列出。

| 策略 | 插入行为 |
| --- | --- |
| `direct` | 按估计孔轴推进，在目标深度停留至成功或预算耗尽 |
| `fixed_search` | 每次插入达到预设时限后，先轴向回退，再移动到下一个固定横向候选位置 |
| `contact_recovery` | 使用相同的搜索候选、移动速度和单次时限。接触力达到阈值且连续 12 个采样的净前进量小于 1.5 mm 时，提前回退重试 |

末端位置以估计孔轴为参考。控制阶段使用末端位置及插销与夹具之间的仿真接触力。成功由任务环境单独判定。每个控制步读取一次接触力，日志中的峰值取这些样本的最大值。[ManiSkill 接触力接口](https://maniskill.readthedocs.io/en/latest/user_guide/tutorials/custom_tasks/advanced.html#contact-forces)

## 运行

使用已配置的 ManiSkill Python 环境，从仓库根目录执行。依赖版本与软件 Vulkan 配置见[复现指南](../../REPRODUCE.md)。

```bash
conda activate maniskill-repro
env -u DISPLAY -u WAYLAND_DISPLAY OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  python -m experiments.peg_recovery.run \
  --seeds 100 101 102 103 104 --offsets 0 3 6 9 \
  --budget 180 --force-threshold-n 3 \
  --output-dir runs/peg-recovery/example
```

`--output-dir` 需指向新目录。添加 `--record` 可用 Mesa 离屏渲染录制该次运行的试验视频。批量评估使用默认的无录像模式。

| 产物 | 内容 |
| --- | --- |
| `config.json` | 种子、偏差、控制步数预算、接触力阈值和依赖版本 |
| `trials.csv` | 每次试验的成败、步数、提前回退次数和失败原因 |
| `steps.csv` | 逐控制步命令、实际末端位置、接触力、当前阶段和成功标记 |
| `summary.csv` | 每个策略与偏差档位的试验数、成功率和 95% Wilson 区间 |
| `success-vs-offset.png` | 成功率随偏差变化的曲线 |
| `peak-force-vs-offset.png` | 按相同种子和偏差配对的峰值力差值 |

## 首轮独立验证

用种子 0–4 检查控制和卡滞检测逻辑，然后固定参数。正式验证使用种子 100–119、4 档横向偏差和 3 种策略，共 240 次试验。每次插入阶段最多 180 个控制步，接触力阈值为 3 N。所有准备动作均完成。

| 横向偏差 | 直接插入 | 固定搜索 | 接触恢复 |
| ---: | ---: | ---: | ---: |
| 0 mm | 15/20 | 15/20 | 15/20 |
| 3 mm | 10/20 | 10/20 | 11/20 |
| 6 mm | 2/20 | 2/20 | 5/20 |
| 9 mm | 0/20 | 0/20 | 0/20 |

6 mm 偏差下，相对固定搜索，接触恢复在 4 个种子上把失败变成成功，另有 1 个种子从成功变成失败。同种子配对的采样峰值接触力下降量中位数为 29.4 N。这是单个仿真任务上的首轮结果。

![三种策略在四档横向偏差下的成功率及区间](results/success-vs-offset.png)

种子 107 的 6 mm 对照录像中，直接插入用完 180 步，接触恢复回退三次并在第 173 步成功。录像的结果和峰值力与无录像验证一致。[对照录像](results/seed-107-6mm.mp4) · [接触力配对图](results/peak-force-vs-offset.png) · [逐试验数据](results/trials.csv) · [逐步日志（gzip）](results/steps.csv.gz) · [汇总表](results/summary.csv) · [验证配置](results/config.json)

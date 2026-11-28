# Kinematic Atlas

Robot simulation experiments in manipulation, locomotion, and drawing.

这里收录我在本地运行、录制和整理的机器人仿真实验。当前系列基于 ManiSkill 3.0.1，在 WSL2 上完成了 **19 个任务、23 条通过成功判定的轨迹**，包括 17 组官方运动规划解法和 6 组官方示范动作回放。仿真在 CPU 上运行，视频使用 Mesa 软件渲染。

## 自研实验

点击动图可打开对应的完整 MP4 对照录像。

### 插装卡滞检测与恢复

研究机械臂在孔位估计偏差下的表现。在同样的准备动作和控制步数预算下，比较直接插入、固定搜索和基于接触力及末端前进量的恢复策略。首轮独立验证共运行 240 次试验。[实验设计、结果与复现命令](experiments/peg_recovery/README.md)

[![孔位偏差 6 mm 时的直接插入与接触恢复并排对照](preview/peg-recovery.gif)](experiments/peg_recovery/results/seed-107-6mm.mp4)

### 三项精细操作配对评测

实现非对称键槽落座、导轨滑扣锁定和旋转拨杆闭合。任务使用自定义 PhysX 接触场景和笛卡尔驱动工具，共完成 156 个留出验证场景，每个场景运行一对试验。[任务实现与评测结果](experiments/precision_suite/README.md)

[![键槽落座、滑扣锁定与拨杆闭合的基线和反馈策略并排对照](preview/precision-suite.gif)](experiments/precision_suite/results/paired-comparisons.mp4)

## 示例任务

[![20 段机器人仿真组成的 4 行 × 5 列动态拼接](preview/simulation-montage.gif)](preview/simulation-montage.mp4)

20 段仿真覆盖 19 个任务，其中插充电器任务展示了 Panda 和 xArm6 两种机器人。各片段统一了播放时长。点击动图查看高清 MP4，各任务的原速录像见下方列表。

[复现步骤](REPRODUCE.md) · [完整结果表](results.csv) · [官方回放来源](replay_sources.csv) · [许可与署名](ATTRIBUTION.md)

## 录像与轨迹

每条轨迹包含 MP4、HDF5 和 JSON。表中步数为首次触发任务成功条件的步数。12 条在默认回合时限内成功，11 条在官方解法继续执行后成功。结果表保留完整轨迹长度。

### Panda 系列规划

| 任务 | 首次成功步 / 默认上限 | 视频 | 轨迹 | 元数据 |
| --- | ---: | --- | --- | --- |
| `DrawSVG-v1` | 298 / 500 | [MP4](planned/panda/DrawSVG-v1/demo.mp4) | [HDF5](planned/panda/DrawSVG-v1/trajectory.h5) | [JSON](planned/panda/DrawSVG-v1/trajectory.json) |
| `DrawTriangle-v1` | 233 / 300 | [MP4](planned/panda/DrawTriangle-v1/demo.mp4) | [HDF5](planned/panda/DrawTriangle-v1/trajectory.h5) | [JSON](planned/panda/DrawTriangle-v1/trajectory.json) |
| `LiftPegUpright-v1` | 169 / 50 | [MP4](planned/panda/LiftPegUpright-v1/demo.mp4) | [HDF5](planned/panda/LiftPegUpright-v1/trajectory.h5) | [JSON](planned/panda/LiftPegUpright-v1/trajectory.json) |
| `PegInsertionSide-v1` | 166 / 100 | [MP4](planned/panda/PegInsertionSide-v1/demo.mp4) | [HDF5](planned/panda/PegInsertionSide-v1/trajectory.h5) | [JSON](planned/panda/PegInsertionSide-v1/trajectory.json) |
| `PickCube-v1` | 46 / 50 | [MP4](planned/panda/PickCube-v1/demo.mp4) | [HDF5](planned/panda/PickCube-v1/trajectory.h5) | [JSON](planned/panda/PickCube-v1/trajectory.json) |
| `PlaceSphere-v1` | 115 / 50 | [MP4](planned/panda/PlaceSphere-v1/demo.mp4) | [HDF5](planned/panda/PlaceSphere-v1/trajectory.h5) | [JSON](planned/panda/PlaceSphere-v1/trajectory.json) |
| `PlugCharger-v1` | 152 / 200 | [MP4](planned/panda/PlugCharger-v1/demo.mp4) | [HDF5](planned/panda/PlugCharger-v1/trajectory.h5) | [JSON](planned/panda/PlugCharger-v1/trajectory.json) |
| `PullCube-v1` | 55 / 50 | [MP4](planned/panda/PullCube-v1/demo.mp4) | [HDF5](planned/panda/PullCube-v1/trajectory.h5) | [JSON](planned/panda/PullCube-v1/trajectory.json) |
| `PullCubeTool-v1` | 210 / 100 | [MP4](planned/panda/PullCubeTool-v1/demo.mp4) | [HDF5](planned/panda/PullCubeTool-v1/trajectory.h5) | [JSON](planned/panda/PullCubeTool-v1/trajectory.json) |
| `PushCube-v1` | 63 / 50 | [MP4](planned/panda/PushCube-v1/demo.mp4) | [HDF5](planned/panda/PushCube-v1/trajectory.h5) | [JSON](planned/panda/PushCube-v1/trajectory.json) |
| `StackCube-v1` | 102 / 50 | [MP4](planned/panda/StackCube-v1/demo.mp4) | [HDF5](planned/panda/StackCube-v1/trajectory.h5) | [JSON](planned/panda/StackCube-v1/trajectory.json) |
| `StackPyramid-v1` | 171 / 250 | [MP4](planned/panda/StackPyramid-v1/demo.mp4) | [HDF5](planned/panda/StackPyramid-v1/trajectory.h5) | [JSON](planned/panda/StackPyramid-v1/trajectory.json) |

### xArm6 规划

| 任务 | 首次成功步 / 默认上限 | 视频 | 轨迹 | 元数据 |
| --- | ---: | --- | --- | --- |
| `PickCube-v1` | 76 / 50 | [MP4](planned/xarm6/PickCube-v1/demo.mp4) | [HDF5](planned/xarm6/PickCube-v1/trajectory.h5) | [JSON](planned/xarm6/PickCube-v1/trajectory.json) |
| `PlugCharger-v1` | 159 / 200 | [MP4](planned/xarm6/PlugCharger-v1/demo.mp4) | [HDF5](planned/xarm6/PlugCharger-v1/trajectory.h5) | [JSON](planned/xarm6/PlugCharger-v1/trajectory.json) |
| `PushCube-v1` | 189 / 50 | [MP4](planned/xarm6/PushCube-v1/demo.mp4) | [HDF5](planned/xarm6/PushCube-v1/trajectory.h5) | [JSON](planned/xarm6/PushCube-v1/trajectory.json) |
| `StackCube-v1` | 221 / 50 | [MP4](planned/xarm6/StackCube-v1/demo.mp4) | [HDF5](planned/xarm6/StackCube-v1/trajectory.h5) | [JSON](planned/xarm6/StackCube-v1/trajectory.json) |

### SO100 规划

| 任务 | 首次成功步 / 默认上限 | 视频 | 轨迹 | 元数据 |
| --- | ---: | --- | --- | --- |
| `PickCubeSO100-v1` | 83 / 50 | [MP4](planned/so100/PickCubeSO100-v1/demo.mp4) | [HDF5](planned/so100/PickCubeSO100-v1/trajectory.h5) | [JSON](planned/so100/PickCubeSO100-v1/trajectory.json) |

### 官方示范动作回放

| 任务 | 首次成功步 / 默认上限 | 视频 | 轨迹 | 元数据 |
| --- | ---: | --- | --- | --- |
| `AnymalC-Reach-v1` | 53 / 200 | [MP4](replay/AnymalC-Reach-v1/episode.mp4) | [HDF5](replay/AnymalC-Reach-v1/trajectory.h5) | [JSON](replay/AnymalC-Reach-v1/trajectory.json) |
| `PokeCube-v1` | 9 / 50 | [MP4](replay/PokeCube-v1/episode.mp4) | [HDF5](replay/PokeCube-v1/trajectory.h5) | [JSON](replay/PokeCube-v1/trajectory.json) |
| `PushT-v1` | 25 / 100 | [MP4](replay/PushT-v1/episode.mp4) | [HDF5](replay/PushT-v1/trajectory.h5) | [JSON](replay/PushT-v1/trajectory.json) |
| `RollBall-v1` | 35 / 80 | [MP4](replay/RollBall-v1/episode.mp4) | [HDF5](replay/RollBall-v1/trajectory.h5) | [JSON](replay/RollBall-v1/trajectory.json) |
| `TwoRobotPickCube-v1` | 31 / 100 | [MP4](replay/TwoRobotPickCube-v1/episode.mp4) | [HDF5](replay/TwoRobotPickCube-v1/trajectory.h5) | [JSON](replay/TwoRobotPickCube-v1/trajectory.json) |
| `TwoRobotStackCube-v1` | 17 / 100 | [MP4](replay/TwoRobotStackCube-v1/episode.mp4) | [HDF5](replay/TwoRobotStackCube-v1/trajectory.h5) | [JSON](replay/TwoRobotStackCube-v1/trajectory.json) |

xArm6 的 `PlugCharger-v1` 视频按成功求解时保存的仿真状态逐帧渲染。该轨迹的动作也从记录的初始状态重新执行，逐步核对了成功标记。

## 许可

复现代码、实验代码和数值数据按 Apache-2.0 发布。视频和动图按 CC BY-NC 4.0 的非商业条款分享。上游来源、署名及资产许可见 [ATTRIBUTION.md](ATTRIBUTION.md)。

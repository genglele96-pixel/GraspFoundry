# Kinematic Atlas

Robot manipulation scenes and simulation demonstrations.

## 机器人操作任务图谱

围绕物体、夹具和任务目标搭建场景，按主要操作能力组织 6 类任务。每类并排展示 8 条仿真轨迹，所有片段按原片的 **2 倍速**播放。点击动图可打开高清 MP4。[基准对比、48 项任务与来源](experiments/grasping/BENCHMARKS.md)

### 目标辨识与抓取

桌面、书架和试管架内放置形状或外观相近的物体。任务用名称、类别或标识指定目标，要求机械臂在相邻物体留下的空隙中对准夹爪并完成稳定夹取。

[![目标辨识和抓取的八项任务](preview/benchmark/target-selection.gif)](preview/benchmark/target-selection.mp4)

### 空间定位与归位

场景用书架层位、试管架孔位、餐盘、托盘和球袋规定目标或落点。机械臂需要根据物体之间的空间关系选目标，并控制搬运和释放位置。

[![空间定位和归位的八项任务](preview/benchmark/spatial-placement.gif)](preview/benchmark/spatial-placement.mp4)

### 接触控制与工具操作

在桌面上布置可滑动或滚动的工件，并加入拉钩、笔和锤子。任务涵盖推拉、滚球、描线和敲击，要求控制接触方向、轨迹和施力时机。

[![接触控制和工具操作的八项任务](preview/benchmark/contact-and-tools.gif)](preview/benchmark/contact-and-tools.mp4)

### 姿态对齐与精密装配

通过孔位、插座、键槽、支架和可堆叠工件限制目标位姿。夹爪或受控探头要对准配合面，控制插入方向或释放姿态，使零件落座或保持堆叠稳定。[插装恢复实验](experiments/peg_recovery/README.md) · [精细操作配对评测](experiments/precision_suite/README.md)

[![姿态对齐和精密装配的八项任务](preview/benchmark/precision-assembly.gif)](preview/benchmark/precision-assembly.mp4)

### 关节机构操控

场景包含抽屉、柜门、开关、转钮、滑扣和拨杆。操作者需要先对准把手或触点，再沿滑轨或绕铰链运动，直到机构进入要求的开合或锁定状态。

[![关节机构操控的八项任务](preview/benchmark/articulated-fixtures.gif)](preview/benchmark/articulated-fixtures.mp4)

### 多步任务与双臂协作

在共享工作区放置多个物体和操作目标。机械臂按顺序完成上架或整理。双臂场景还涉及交接、分工、同步搬运以及避开对方的操作空间。

[![多步任务和双臂协作的八项任务](preview/benchmark/sequences-and-coordination.gif)](preview/benchmark/sequences-and-coordination.mp4)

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

复现代码、实验代码和数值数据按 Apache-2.0 发布。视频的剪辑与本合集制作的画面按 CC BY-NC 4.0 分享，画面中的上游资产沿用各自的许可。[来源与许可](ATTRIBUTION.md)

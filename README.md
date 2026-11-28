# Kinematic Atlas

Robot-arm grasping and precision assembly in simulation.

## 机械臂操作仿真

按操作对象并排展示同类任务。点击动图可打开对应的完整拼接 MP4。[运行记录、复现命令与来源](experiments/grasping/README.md)

### 图书抓取与上架

我在本地搭建了书架抓取与上架仿真。机械臂需要在相邻图书之间对准夹爪，稳定抽出指定的书。排序上架还要求机械臂控制书本姿态，并按指定顺序摆放。排序片段以 2 倍速播放。[排序上架原速录像](experiments/grasping/results/book_rearrange.mp4)

[![按书名取书、按位置取书和排序上架并排仿真](experiments/grasping/results/books.gif)](experiments/grasping/results/books.mp4)

### 试管抓取

复现 VLABench 的按标签取试管和按架位取试管。

[![按标签与按架位取试管的并排仿真](experiments/grasping/results/tubes.gif)](experiments/grasping/results/tubes.mp4)

### 水果抓取与装盘

机械臂夹住苹果的曲面并将它放进餐盘。取橙子时，桌面上另有一个外观相同的橙子，机械臂需要从指定托盘内取出正确目标并移到餐盘上方。

[![苹果装盘与从指定托盘取橙子的并排仿真](experiments/grasping/results/fruit.gif)](experiments/grasping/results/fruit.mp4)

### 台球抓取与入袋

机械臂从多颗外观不同的球里夹起目标。一项允许放入任意球袋，另一项要求把指定花色的球送到右侧中袋，考验圆球夹持和落点控制。

[![按球号抓取台球和放入指定球袋的并排仿真](experiments/grasping/results/billiards.gif)](experiments/grasping/results/billiards.mp4)

### 桌面薄件抓取

在 ManiSkill 中设计两项 Panda 抓取任务：从窄槽拔取门禁卡，以及抓起传感器模块后放入定位托盘。两项任务各在 5 个初始摆位下通过仿真判定。[任务实现、验收条件与运行命令](experiments/grasping/README.md)

[![拔取门禁卡与传感器模块归位的并排仿真](experiments/grasping/results/desktop.gif)](experiments/grasping/results/desktop.mp4)

### 精细装配与接触恢复

机械臂插装卡滞恢复，以及键槽落座、滑扣锁定与拨杆闭合的配对评测。[插装恢复](experiments/peg_recovery/README.md) · [精细装配](experiments/precision_suite/README.md)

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

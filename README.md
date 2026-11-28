# Kinematic Atlas

Robot-arm grasping and precision assembly in simulation.

## 机械臂操作仿真

按操作对象并排展示同类任务。点击动图可打开对应的完整拼接 MP4。

### 图书抓取与上架

复现 VLABench 的按书名取书、按书架位置取书和排序上架。拼接中排序片段以 5 倍速播放。[排序上架原速录像](experiments/grasping/results/book_rearrange.mp4)

[![按书名取书、按位置取书和排序上架并排仿真](experiments/grasping/results/books.gif)](experiments/grasping/results/books.mp4)

### 试管抓取

复现 VLABench 的按标签取试管和按架位取试管。

[![按标签与按架位取试管的并排仿真](experiments/grasping/results/tubes.gif)](experiments/grasping/results/tubes.mp4)

### 桌面薄件抓取

在 ManiSkill 中设计两项 Panda 抓取任务：从窄槽拔取门禁卡，以及抓起传感器模块后放入定位托盘。两项任务各在 5 个初始摆位下通过仿真判定。[任务实现、验收条件与运行命令](experiments/grasping/README.md)

[![拔取门禁卡与传感器模块归位的并排仿真](experiments/grasping/results/desktop.gif)](experiments/grasping/results/desktop.mp4)

### 精细装配与接触恢复

机械臂插装卡滞恢复，以及键槽落座、滑扣锁定与拨杆闭合的配对评测。[插装恢复](experiments/peg_recovery/README.md) · [精细装配](experiments/precision_suite/README.md)

## 许可

复现代码、实验代码和数值数据按 Apache-2.0 发布。视频的剪辑与本合集制作的画面按 CC BY-NC 4.0 分享，画面中的上游资产沿用各自的许可。[来源与许可](ATTRIBUTION.md)

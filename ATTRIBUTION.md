# 来源与许可

## 许可范围

复现与实验代码、补丁、数值轨迹、评测日志和统计图采用 Apache License 2.0。六项由官方演示派生的轨迹及元数据沿用上游数据集的 Apache-2.0 许可。ManiSkill 上游代码及其第三方代码保留原有声明。[Apache 2.0 正文](LICENSE) · [ManiSkill 第三方声明](licenses/ManiSkill-THIRD-PARTY.txt)

本合集制作的录像及剪辑按 CC BY-NC 4.0 分享，画面中的上游资产沿用各自的许可。官方任务复现、插装恢复及桌面薄件抓取的录像含 ManiSkill 仿真资产。三项精细操作的对照录像使用本合集实现的程序化夹具。引用或改编媒体时请注明本合集及适用的资产来源，附上许可链接并标明修改。[ManiSkill 资产许可](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/README.md#license) · [CC BY-NC 4.0 正文](licenses/CC-BY-NC-4.0.txt)

## VLABench 抓取仿真

图书、试管、水果及台球录像在基于 `cf588fe60c0c7282174fe979f5913170cfe69017` 的 OpenMOSS/VLABench 工作副本中运行并录制，使用其 MuJoCo 场景、机器人及物体资产。图书录像截取了统一的固定视角，排序片段的拼接版做了加速处理。VLABench 源码采用 MIT 许可，场景和物体素材由上游分发并保有各自的权利声明。[VLABench 项目](https://github.com/OpenMOSS/VLABench/tree/cf588fe60c0c7282174fe979f5913170cfe69017) · [MIT 许可](https://github.com/OpenMOSS/VLABench/blob/cf588fe60c0c7282174fe979f5913170cfe69017/LICENSE.txt) · [论文](https://arxiv.org/abs/2412.18194)

## LIBERO 与 RoboTwin 2.0 演示

LIBERO 片段来自 Liu、Zhu 等人的官方示范数据，使用修订 `f13aa24a3da8c43c7225569f28c562979fa0e35a` 中 `demo_0` 的工作区图像。数据源标注为 Apache-2.0。图谱将帧转为视频，并统一拼接速度。[LIBERO 项目](https://libero-project.github.io/) · [固定数据版本](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/tree/f13aa24a3da8c43c7225569f28c562979fa0e35a)

RoboTwin 2.0 片段来自 Tianxing Chen 等人发布的专家数据，使用修订 `3dc3b798668feb99ac61cc9086d84cbcc3d79186` 中的 `demo_clean` 视频。数据源标注为 MIT。图谱保留头部相机画面，并做了缩放、倍速和版面拼接。各片段的原始数据位置和回合编号列在任务图谱中。[论文](https://arxiv.org/abs/2506.18088) · [固定数据版本](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/tree/3dc3b798668feb99ac61cc9086d84cbcc3d79186) · [上游 MIT 声明](licenses/RoboTwin-MIT.txt) · [任务索引](experiments/grasping/BENCHMARKS.md)

## ManiSkill 与官方演示

仿真环境和运动规划示例来自 ManiSkill 贡献者。使用的版本为 `v3.0.1`，提交为 `a4a4f9272ad64b1564035874b605ceb687b63ed8`。绘图任务使用了本合集修改的 PandaStick 规划器初始化调用，以匹配 ManiSkill 3.0.1 的基类参数。 [ManiSkill 固定提交](https://github.com/mani-skill/ManiSkill/tree/a4a4f9272ad64b1564035874b605ceb687b63ed8) · [复现补丁](patches/)

插装恢复实验的抓取和预插入过程改编自该提交的 Panda 插装规划示例。本合集在此基础上实现估计误差注入、配对重放和接触反馈控制。[上游插装示例](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py) · [插装实验](experiments/peg_recovery/README.md)

引用论文可使用 Stone Tao 等人发表于 2025 年 Robotics: Science and Systems 的 *ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI*。 [论文](https://arxiv.org/abs/2410.00425) · [上游引用信息](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/CITATION.cff)

六项回放使用 SU Lab 在 Hugging Face 发布的 `haosulab/ManiSkill_Demonstrations`，修订版本为 `d674485bbffdd533914e52d272fdda34c0515608`。本合集从各源任务选取成功回合，在 CPU 仿真中回放动作，并导出轨迹、元数据及重渲染录像。原始文件与回合编号见来源清单。 [数据集与 Apache-2.0 声明](https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations) · [固定数据集版本](https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations/tree/d674485bbffdd533914e52d272fdda34c0515608) · [回放来源清单](replay_sources.csv)

## 机器人资产

- **SO100** 使用 ManiSkill 3.0.1 随附的模型，源自 The Robot Studio 的 SO-ARM100，采用 Apache-2.0。ManiSkill 调整了关节和碰撞模型。 [ManiSkill 固定版本的资产与声明](https://github.com/mani-skill/ManiSkill/tree/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/assets/robots/so100) · [SO-ARM100 原项目](https://github.com/TheRobotStudio/SO-ARM100)
- **xArm6** 使用 `haosulab/ManiSkill-XArm6` 的 Apache-2.0 资产，版本为 `v0.1.1`，提交为 `438e7e4ecbdc0b21e2c2e24d7b19a731d98599bf`。 [xArm6 固定版本](https://github.com/haosulab/ManiSkill-XArm6/tree/438e7e4ecbdc0b21e2c2e24d7b19a731d98599bf)
- **ANYmal C** 使用 `haosulab/ManiSkill-ANYmalC` 的 `v0.1.1`，提交为 `b0a20f72f89298b9176a011f0f1af5c714072d34`。模型改编自 ANYbotics 的机器人描述，版权归 ANYbotics AG（2020），采用 BSD-3-Clause。 [ANYmal C 固定版本](https://github.com/haosulab/ManiSkill-ANYmalC/tree/b0a20f72f89298b9176a011f0f1af5c714072d34) · [BSD-3-Clause 声明](licenses/ANYmalC-BSD-3-Clause.txt)

## DOMINO 动态物体操作

五任务评测使用 H-EmbodVis/DOMINO 提交 `9c94f2d3a700fff3b65f041df4038d497139ed1f` 并应用本合集的部署补丁。DOMINO 上游为 Apache-2.0，补丁涉及的策略代码保留文件原有版权声明。评测录像由本地策略闭环控制仿真生成。16 项拼接还收录本机生成的 DOMINO 专家规划演示。两类录像均使用上游 RoboTwin 2.0 物体和 Aloha-AgileX 资产。录像及拼接预览适用本页的 CC BY-NC 4.0 媒体条款，画面中的上游资产沿用各自许可。模型检查点和完整资产由各上游分发。[DOMINO 源码与许可](https://github.com/H-EmbodVis/DOMINO/tree/9c94f2d3a700fff3b65f041df4038d497139ed1f) · [RoboTwin 2.0 资产来源](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0) · [实验与权重来源](experiments/dynamic_manipulation/ARTIFACTS.md)

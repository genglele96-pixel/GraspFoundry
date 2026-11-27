# 来源与许可

## 许可范围

复现脚本、补丁、结果索引和 HDF5/JSON 轨迹数据采用 Apache License 2.0。六项由官方演示派生的轨迹及元数据沿用上游数据集的 Apache-2.0 许可。ManiSkill 上游代码及其第三方代码保留原有声明。 [Apache 2.0 正文](LICENSE) · [ManiSkill 第三方声明](licenses/ManiSkill-THIRD-PARTY.txt)

MP4 录像和从录像生成的 GIF 展示了 ManiSkill 仿真资产。本合集按 CC BY-NC 4.0 提供这些媒体，仅限非商业使用。引用或改编时请注明 ManiSkill 贡献者、本合集及适用的资产来源，附上许可链接并标明修改。画面中的第三方资产仍遵循各自的许可。 [ManiSkill 资产许可](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/README.md#license) · [CC BY-NC 4.0 正文](licenses/CC-BY-NC-4.0.txt)

## ManiSkill 与官方演示

仿真环境和运动规划示例来自 ManiSkill 贡献者。使用的版本为 `v3.0.1`，提交为 `a4a4f9272ad64b1564035874b605ceb687b63ed8`。绘图任务使用了本合集修改的 PandaStick 规划器初始化调用，以匹配 ManiSkill 3.0.1 的基类参数。 [ManiSkill 固定提交](https://github.com/mani-skill/ManiSkill/tree/a4a4f9272ad64b1564035874b605ceb687b63ed8) · [复现补丁](patches/)

引用论文可使用 Stone Tao 等人发表于 2025 年 Robotics: Science and Systems 的 *ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI*。 [论文](https://arxiv.org/abs/2410.00425) · [上游引用信息](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/CITATION.cff)

六项回放使用 SU Lab 在 Hugging Face 发布的 `haosulab/ManiSkill_Demonstrations`，修订版本为 `d674485bbffdd533914e52d272fdda34c0515608`。本合集从各源任务选取成功回合，在 CPU 仿真中回放动作，并导出轨迹、元数据及重渲染录像。原始文件与回合编号见来源清单。 [数据集与 Apache-2.0 声明](https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations) · [固定数据集版本](https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations/tree/d674485bbffdd533914e52d272fdda34c0515608) · [回放来源清单](replay_sources.csv)

## 机器人资产

- **SO100** 使用 ManiSkill 3.0.1 随附的模型，源自 The Robot Studio 的 SO-ARM100，采用 Apache-2.0。ManiSkill 调整了关节和碰撞模型。 [ManiSkill 固定版本的资产与声明](https://github.com/mani-skill/ManiSkill/tree/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/assets/robots/so100) · [SO-ARM100 原项目](https://github.com/TheRobotStudio/SO-ARM100)
- **xArm6** 使用 `haosulab/ManiSkill-XArm6` 的 Apache-2.0 资产，版本为 `v0.1.1`，提交为 `438e7e4ecbdc0b21e2c2e24d7b19a731d98599bf`。 [xArm6 固定版本](https://github.com/haosulab/ManiSkill-XArm6/tree/438e7e4ecbdc0b21e2c2e24d7b19a731d98599bf)
- **ANYmal C** 使用 `haosulab/ManiSkill-ANYmalC` 的 `v0.1.1`，提交为 `b0a20f72f89298b9176a011f0f1af5c714072d34`。模型改编自 ANYbotics 的机器人描述，版权归 ANYbotics AG（2020），采用 BSD-3-Clause。 [ANYmal C 固定版本](https://github.com/haosulab/ManiSkill-ANYmalC/tree/b0a20f72f89298b9176a011f0f1af5c714072d34) · [BSD-3-Clause 声明](licenses/ANYmalC-BSD-3-Clause.txt)

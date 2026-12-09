# 机器人操作任务图谱

图谱按任务成功所依赖的主要操作归类。每个面板是一条仿真轨迹，来自本地运行、动作回放或上游演示。各基准保留各自的终止和成功定义。视频以源录像的 2 倍速播放，面板同步起播，较短的录像停在末帧。

## 五套基准的任务设计

| 基准 | 场景设计 | 评测重点 |
| --- | --- | --- |
| ManiSkill 3 | SAPIEN / PhysX 刚体仿真，包含多种机器人、物体几何和初始化分布。任务卡列出观测、时限和成功条件。 | 抓取、接触推进、姿态对齐、插接和控制。任务可用状态或视觉观测运行，支持 GPU 并行。 [任务目录](https://maniskill.readthedocs.io/en/latest/tasks/) |
| VLABench | MuJoCo 场景包含语义标签、干扰物和位置变化。论文划分 60 类基础任务和 40 类组合任务。 | 从指令定位对象和空间关系，并在需要时分解成多步操作。 [项目与任务示例](https://vlabench.github.io/) |
| LIBERO | 在 MuJoCo 家庭场景用语言和 BDDL 定义目标。Spatial、Object、Goal 分别控制空间关系、物体或目标变化，LIBERO-100 进一步分为 90 项预训练任务和 10 项下游任务。 | 在受控分布变化下检验知识迁移，长程任务还要求达成多个目标条件。 [项目说明](https://github.com/Lifelong-Robot-Learning/LIBERO) · [官方数据](https://libero-project.github.io/datasets) |
| RoboTwin 2.0 | 50 项操作任务覆盖五种机器人本体，自动生成专家轨迹，并可改变桌面干扰物、灯光、背景、台面高度和指令。 | 双臂交接、协作搬运和操作顺序，以及改变环境后的泛化。 [任务卡](https://robotwin-platform.github.io/doc/tasks/) · [项目说明](https://robotwin-platform.github.io/) |
| DOMINO | 在 RoboTwin 2.0 场景中增加自主运动的物体或放置目标，提供动态拦截、跟踪与三级运动复杂度。 | 移动物体抓取、运动交接和追踪放置。使用成功率、操作得分和工作区越界判断。[五项动态操作实测](../dynamic_manipulation/README.md) |

## ManiSkill 中的其他任务设计

本项目检查了 ManiSkill v3.0.1 中的环境注册和任务卡。下表列出除了基础桌面抓取以外可以使用的不同场景。上游任务目录给出了模型资产的下载方式以及是否提供演示。[本地使用的固定提交](https://github.com/mani-skill/ManiSkill/tree/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/envs/tasks)

| 设计 | 实例 | 任务怎样变化 |
| --- | --- | --- |
| 多物体与双臂 | `TwoRobotPickCube-v1`、`TwoRobotStackCube-v1` | 两臂具有不同的工作区，分别拾取或协作完成堆叠。 [桌面任务卡](https://maniskill.readthedocs.io/en/latest/tasks/table_top_gripper/) |
| 形状配准与装配 | `AssemblingKits-v1`、`FMBAssembly1Easy-v1` | 套件装配要求把错位零件放进匹配的形状槽。FMB 使用装配板、重定向夹具和带孔零件。 [套件装配源码](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/envs/tasks/tabletop/assembling_kits.py) · [FMB 装配源码](https://github.com/mani-skill/ManiSkill/blob/a4a4f9272ad64b1564035874b605ceb687b63ed8/mani_skill/envs/tasks/fmb/fmb.py) |
| 关节机构与移动操作 | `TurnFaucet-v1`、`OpenCabinetDrawer-v1`、`OpenCabinetDoor-v1`、`RoboCasaKitchen-v1` | 在水龙头或柜体上定位接触点，按关节自由度施力。柜体任务还需移动底盘接近把手。RoboCasa 提供可组合的厨房场景基类。 [移动操作任务卡](https://maniskill.readthedocs.io/en/latest/tasks/mobile_manipulation/) |
| 灵巧手 | `RotateSingleObjectInHandLevel0-v1`、`RotateValveLevel0-v1`、`InsertFlower-v1` | 用多指调节接触和物体朝向，任务可按难度设置不同的旋转和插入要求。 [灵巧手任务卡](https://maniskill.readthedocs.io/en/latest/tasks/dextrous/) |
| 经典控制 | `MS-CartpoleSwingUp-v1`、`MS-HopperHop-v1` | 在倒立摆和跳跃模型上评估能量输入、姿势稳定和周期控制。 [控制任务卡](https://maniskill.readthedocs.io/en/latest/tasks/control/) |
| 全身运动与协同操作 | `AnymalC-Reach-v1`、`UnitreeG1TransportBox-v1` | 从四足目标到达扩展到人形双手搬运，涉及平衡、移动和末端约束。 [人形任务卡](https://maniskill.readthedocs.io/en/latest/tasks/humanoid/) |
| 数字孪生与社区任务 | BridgeData v2 场景、ManiSkill-HAB | 重建真实策略的评测场景，或把抓取、开门、搬运等技能串成长程家庭整理。 [数字孪生](https://maniskill.readthedocs.io/en/latest/tasks/digital_twins/) · [社区基准](https://maniskill.readthedocs.io/en/latest/tasks/external/) |

## 六类视频任务索引

各表按视频从左到右、从上到下排列。LIBERO 画面采自官方遥操作示范的工作区相机，RoboTwin 画面采自上游专家轨迹的头部相机。ManiSkill、本地夹具任务及 VLABench 回合采用本地仿真记录。图谱展示操作轨迹，各基准的评测结果应结合对应的初态、预算和成功条件解读。[数据与媒体来源](../../ATTRIBUTION.md)

### 目标辨识与抓取

[拼接 MP4](../../preview/benchmark/target-selection.mp4)

| 任务 | 基准与任务编号 | 回合 | 来源 |
| --- | --- | --- | --- |
| 抓取目标方块 | ManiSkill 3 · `PickCube-v1` | panda · 种子 2 规划，首次成功 46 步，默认上限 50 | [本地录像](../../planned/panda/PickCube-v1/demo.mp4) |
| 蓝卡拔取 | GraspFoundry · `card_extract` | 种子 20 · 位置控制 | [桌面抓取记录](results/desktop-trials.json) |
| 按书名取书 | VLABench · `select_book` | 本地专家回合 · 种子 43 | [图书运行记录](results/books.json) |
| 按类别取书 | VLABench · `select_specific_type_book` | 本地专家回合 · 种子 2042 | [图书任务定义](https://github.com/OpenMOSS/VLABench/blob/cf588fe60c0c7282174fe979f5913170cfe69017/VLABench/tasks/hierarchical_tasks/primitive/select_book_series.py) |
| 按标签取管 | VLABench · `select_chemistry_tube` | 本地专家回合 · 种子 42 | [运行记录](results/tubes.json) |
| 辨认并抓取苹果 | VLABench · `select_fruit` | 本地专家回合 · 种子 42 | [运行记录](results/fruit.json) |
| 按球号取球 | VLABench · `select_billiards` | 本地专家回合 · 种子 42 | [运行记录](results/billiards.json) |
| 选烧烤酱入篮 | LIBERO · `libero_object_3` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_object/pick_up_the_bbq_sauce_and_place_it_in_the_basket_demo.hdf5) |

### 空间定位与归位

[拼接 MP4](../../preview/benchmark/spatial-placement.mp4)

| 任务 | 基准与任务编号 | 回合 | 来源 |
| --- | --- | --- | --- |
| 按层位取书 | VLABench · `select_book_spatial` | 本地专家回合 · 种子 1042 | [图书运行记录](results/books.json) |
| 按架位取管 | VLABench · `select_chemistry_tube_spatial` | 本地专家回合 · 种子 43 | [运行记录](results/tubes.json) |
| 从指定托盘取橙子 | VLABench · `select_fruit_spatial` | 本地专家回合 · 种子 43 | [运行记录](results/fruit.json) |
| 台球送至指定中袋 | VLABench · `select_billiards_spatial` | 本地专家回合 · 种子 43 | [运行记录](results/billiards.json) |
| 圆球放到支座 | ManiSkill 3 · `PlaceSphere-v1` | panda · 种子 6 规划，首次成功 115 步，默认上限 50 | [本地录像](../../planned/panda/PlaceSphere-v1/demo.mp4) |
| 模块放回定位托盘 | GraspFoundry · `module_to_tray` | 种子 20 · 位置控制 | [桌面抓取记录](results/desktop-trials.json) |
| 取两个参照物之间的碗 | LIBERO · `libero_spatial_0` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_spatial/pick_up_the_black_bowl_between_the_plate_and_the_ramekin_and_place_it_on_the_plate_demo.hdf5) |
| 将碗放到柜顶 | LIBERO · `libero_goal_4` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_goal/put_the_bowl_on_top_of_the_cabinet_demo.hdf5) |

### 接触控制与工具操作

[拼接 MP4](../../preview/benchmark/contact-and-tools.mp4)

| 任务 | 基准与任务编号 | 回合 | 来源 |
| --- | --- | --- | --- |
| 推动 T 形件对齐轮廓 | ManiSkill 3 · `PushT-v1` | 官方回合 668 动作回放，首次成功 25 步，默认上限 100 | [本地录像](../../replay/PushT-v1/episode.mp4) |
| 水平拉动方块 | ManiSkill 3 · `PullCube-v1` | panda · 种子 0 规划，首次成功 55 步，默认上限 50 | [本地录像](../../planned/panda/PullCube-v1/demo.mp4) |
| 用拉钩够取方块 | ManiSkill 3 · `PullCubeTool-v1` | panda · 种子 0 规划，首次成功 210 步，默认上限 100 | [本地录像](../../planned/panda/PullCubeTool-v1/demo.mp4) |
| 推动并滚动圆球 | ManiSkill 3 · `RollBall-v1` | 官方回合 743 动作回放，首次成功 35 步，默认上限 80 | [本地录像](../../replay/RollBall-v1/episode.mp4) |
| 用笔描出三角形 | ManiSkill 3 · `DrawTriangle-v1` | panda · 种子 0 规划，首次成功 233 步，默认上限 300 | [本地录像](../../planned/panda/DrawTriangle-v1/demo.mp4) |
| 推盘到炉灶前 | LIBERO · `libero_goal_5` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_goal/push_the_plate_to_the_front_of_the_stove_demo.hdf5) |
| 挥锤击打方块 | RoboTwin 2.0 · `beat_block_hammer` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/beat_block_hammer/demo_clean.zip) |
| 对准印章并盖印 | RoboTwin 2.0 · `stamp_seal` | demo_clean · aloha_agilex · 回合 0 · 种子 200 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/stamp_seal/demo_clean.zip) |

### 姿态对齐与精密装配

[拼接 MP4](../../preview/benchmark/precision-assembly.mp4)

| 任务 | 基准与任务编号 | 回合 | 来源 |
| --- | --- | --- | --- |
| 将横杆扶正 | ManiSkill 3 · `LiftPegUpright-v1` | panda · 种子 0 规划，首次成功 169 步，默认上限 50 | [本地录像](../../planned/panda/LiftPegUpright-v1/demo.mp4) |
| 侧向插销入孔 | ManiSkill 3 · `PegInsertionSide-v1` | panda · 种子 2 规划，首次成功 166 步，默认上限 100 | [本地录像](../../planned/panda/PegInsertionSide-v1/demo.mp4) |
| 对准插头和插座 | ManiSkill 3 · `PlugCharger-v1` | panda · 种子 0 规划，首次成功 152 步，默认上限 200 | [本地录像](../../planned/panda/PlugCharger-v1/demo.mp4) |
| 双块堆叠 | ManiSkill 3 · `StackCube-v1` | panda · 种子 0 规划，首次成功 102 步，默认上限 50 | [本地录像](../../planned/panda/StackCube-v1/demo.mp4) |
| 三块组成金字塔 | ManiSkill 3 · `StackPyramid-v1` | panda · 种子 2 规划，首次成功 171 步，默认上限 250 | [本地录像](../../planned/panda/StackPyramid-v1/demo.mp4) |
| 对准杯柄挂到架上 | RoboTwin 2.0 · `hanging_mug` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/hanging_mug/demo_clean.zip) |
| 将手机放入支架 | RoboTwin 2.0 · `place_phone_stand` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/place_phone_stand/demo_clean.zip) |
| 对齐叠放三只碗 | RoboTwin 2.0 · `stack_bowls_three` | demo_clean · aloha_agilex · 回合 0 · 种子 1 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/stack_bowls_three/demo_clean.zip) |

### 关节机构操控

[拼接 MP4](../../preview/benchmark/articulated-fixtures.mp4)

| 任务 | 基准与任务编号 | 回合 | 来源 |
| --- | --- | --- | --- |
| 双臂开抽屉并收纳魔方 | RoboTwin 2.0 · `put_object_cabinet` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/put_object_cabinet/demo_clean.zip) |
| 拉开微波炉门 | RoboTwin 2.0 · `open_microwave` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/open_microwave/demo_clean.zip) |
| 拉开中层抽屉 | LIBERO · `libero_goal_0` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_goal/open_the_middle_drawer_of_the_cabinet_demo.hdf5) |
| 旋动炉灶旋钮 | LIBERO · `libero_goal_7` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_goal/turn_on_the_stove_demo.hdf5) |
| 关闭微波炉门 | LIBERO · `libero_90_33` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_90/KITCHEN_SCENE6_close_the_microwave_demo.hdf5) |
| 掀开笔记本屏幕 | RoboTwin 2.0 · `open_laptop` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/open_laptop/demo_clean.zip) |
| 切换开关状态 | RoboTwin 2.0 · `turn_switch` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/turn_switch/demo_clean.zip) |
| 按压订书机 | RoboTwin 2.0 · `press_stapler` | demo_clean · aloha_agilex · 回合 0 · 种子 1 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/press_stapler/demo_clean.zip) |

### 多步任务与双臂协作

[拼接 MP4](../../preview/benchmark/sequences-and-coordination.mp4)

| 任务 | 基准与任务编号 | 回合 | 来源 |
| --- | --- | --- | --- |
| 双臂分工拾取 | ManiSkill 3 · `TwoRobotPickCube-v1` | 官方回合 313 动作回放，首次成功 31 步，默认上限 100 | [本地录像](../../replay/TwoRobotPickCube-v1/episode.mp4) |
| 双臂完成堆叠 | ManiSkill 3 · `TwoRobotStackCube-v1` | 官方回合 12 动作回放，首次成功 17 步，默认上限 100 | [本地录像](../../replay/TwoRobotStackCube-v1/episode.mp4) |
| 图书按序上架 | VLABench · `book_rearrange` | 本地专家回合 · 种子 5043 | [图书运行记录](results/books.json) |
| 双杯分别放到指定餐盘 | LIBERO · `libero_10_4` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_10/LIVING_ROOM_SCENE5_put_the_white_mug_on_the_left_plate_and_put_the_yellow_and_white_mug_on_the_right_plate_demo.hdf5) |
| 放杯入微波炉并关门 | LIBERO · `libero_10_9` | 官方示范 demo_0 · 工作区相机 | [HDF5](https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets/blob/f13aa24a3da8c43c7225569f28c562979fa0e35a/libero_10/KITCHEN_SCENE6_put_the_yellow_and_white_mug_in_the_microwave_and_close_it_demo.hdf5) |
| 方块双臂交接 | RoboTwin 2.0 · `handover_block` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/handover_block/demo_clean.zip) |
| 双手托起锅 | RoboTwin 2.0 · `lift_pot` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/lift_pot/demo_clean.zip) |
| 整理成对鞋子 | RoboTwin 2.0 · `place_dual_shoes` | demo_clean · aloha_agilex · 回合 0 · 种子 0 | [视频包](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0/blob/3dc3b798668feb99ac61cc9086d84cbcc3d79186/dataset/place_dual_shoes/demo_clean.zip) |

## 拼接命令

按索引的面板顺序准备原速片段。生成器自动把每条源时间线缩短至一半，并输出 H.264 MP4 和循环 GIF。使用 FFmpeg、FFprobe 和 Pillow。 [拼接脚本](grid_montage.py)

```bash
python -m experiments.grasping.grid_montage CATEGORY --output-dir preview/benchmark \
  --clip "First task" first.mp4 --clip "Second task" second.mp4  # repeat --clip for all panels
```

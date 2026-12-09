# DOMINO 动态物体操作的方法与实现

## 任务与运动设定

DOMINO 基于 SAPIEN 和 RoboTwin 2.0，把目标物体或放置位置的运动加入桌面操作。同一位置可能对应不同的速度和运动方向，策略需要从时间序列判断目标接下来会到哪里。**动态拦截**要求末端执行器在合适的时间和位置接触移动目标。**动态跟踪**要求机械臂持续调整与移动放置位置的相对位姿。量化评测采用论文图 4 的五项任务，前四项属于动态拦截，第五项属于动态跟踪。专题的 16 项仿真预览另收录了本地生成的专家演示。 [DOMINO 论文 §2.3、附录 B](https://arxiv.org/pdf/2603.15620v3#page=5)

| 任务 | 运动目标 | 操作 |
| --- | --- | --- |
| `adjust_bottle` | 瓶子 | 抓取移动的瓶子并使瓶口朝上 |
| `handover_mic` | 麦克风 | 抓取移动的麦克风并在两臂间交接 |
| `hanging_mug` | 杯子 | 抓取移动的杯子并把它挂上支架 |
| `move_can_pot` | 酱罐 | 抓取移动的酱罐并放到锅旁 |
| `place_container_plate` | 作为放置目标的盘子 | 搬运容器并将其放到移动盘上 |

本机使用双臂 Aloha-AgileX、固定背景与照明、Level 1、动态系数 `α = 0.1`。系数的含义与轨迹等级有关。Level 1 对匀速的采样值设上限，Level 2 的实现检查曲线的平均速度，Level 3 的分段运动允许速度和方向在段间突变。 [轨迹生成代码](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/envs/utils/trajectory_generator.py) · [评测场景配置](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/task_config/demo_clean_dynamic.yml)

| 等级 | 轨迹 | 生成方式 |
| --- | --- | --- |
| Level 1 | 匀速直线 | 速度大小由折叠正态采样后裁剪到 `[0.01, α]` m/s，方向角在平面上均匀采样 |
| Level 2 | 单段多项式曲线 | 采样起点，在起止点之间加扰动生成 3–5 个控制点，分别拟合平面坐标与归一化时间的多项式 |
| Level 3 | 2–3 段直线或多项式曲线 | 用对称 Dirichlet 分布划分各段时长，各段独立选择直线或曲线 |

论文正文用均匀分布描述 Level 1 的速度，附录 D.3 和代码给出具体采样公式 `clip(abs(Normal(0.8α, α/3)), 0.01, α)`，其中 `α/3` 是标准差。场景筛选还限制轨迹采样点和运动延长线，评测时检查运动目标的实际位置。 [论文附录 D.3](https://arxiv.org/pdf/2603.15620v3#page=27) · [SAPIEN 任务基类](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/envs/_base_task.py)

## 仿真与控制配置

| 项目 | 本机设置 |
| --- | --- |
| 物理仿真 | SAPIEN 3.0.0b1，仿真步长 1/250 秒 |
| 场景 | 1.2 × 0.7 m 桌面，高 0.74 m。关闭背景、桌面高度、杂物和照明随机化 |
| 机器人 | Aloha-AgileX 双臂。每臂 6 个旋转关节和 1 个夹爪控制量 |
| 相机 | 仿真 D435。头部固定相机与两只腕部相机各提供 320 × 240 RGB，垂直视场角 37° |
| 轨迹规划与执行 | 专家脚本用 CuRobo v0.7.8 规划。策略评测用关节目标控制，MPlib 0.2.1 的 TOPP 为关节路径生成时间参数 |
| 仿真录像 | 取头部相机。策略评测将控制步录为 10 fps。专家采集按自身采样规则生成视频。拼接以各自源 MP4 的时间轴为准 |

250 Hz 是物理仿真步频。模型按动作块更新，评测录像也有独立的播放速率。[场景与控制源码](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/envs/_base_task.py) · [评测录像设置](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/script/eval_policy.py) · [相机配置](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/task_config/_camera_config.yml) · [本地复现指南](REPRODUCE.md)

## 专家轨迹如何生成

~~~mermaid
flowchart LR
    A["静止场景执行专家计划"] --> B["记录到达时间和操作位姿"]
    B --> C["反推运动目标初始位置"]
    C --> D["恢复初始状态并同步执行"]
    D --> E["验证任务成功并保存轨迹"]
~~~

1. **静态预演。** 专家在目标静止的场景中执行规划，记录到接触或操作阶段所需的仿真步数。仿真步长为 `Δt` 时，所需物理时间为 `T = steps × Δt`。恢复机器人关节、物体位姿和随机状态后，再开始同步回放。
2. **反推轨迹。** 已知机器人将在 `T` 时到达操作位置 `p_end`。对 Level 1 先采样速度向量 `v`，再用 `p_start = p_end − vT` 决定目标的起点，使目标经过计划位置的时间与机械臂到达时间对齐。另两个等级以相同的到达位置和时长约束曲线或最后一个分段。
3. **同步执行。** 仿真推进机械臂与运动目标。目标在运动学控制下沿预设轨迹移动。对于接触后停止的任务，夹爪接触目标时释放运动学控制，抓取由刚体物理接管。任务执行达标后保存同步的多视角 RGB、关节及末端状态和专家动作。DOMINO 全量数据为 117,000 条专家轨迹，覆盖 35 项任务、5 种机器人及多种场景设置。 [论文 §2.2、附录 B.1、D.3](https://arxiv.org/pdf/2603.15620v3#page=27) · [数据集](https://huggingface.co/datasets/h-embodvis/DOMINO)

## PUMA 的历史光流与未来特征监督

PUMA 使用 Qwen3-VL-4B 骨干。策略输入头部、左腕与右腕相机的当前 RGB、历史光流及自然语言指令。当前图像缩放到 `224 × 224`。客户端缓存头部相机图像，按间隔 4 取过去 4 帧，与当前帧形成 4 对相邻采样帧。在 `64 × 64` 上计算 Farnebäck 稠密光流，使用 HSV 色相表示方向、亮度表示归一化后的位移大小，再转为 RGB 输入视觉编码器。回合开始时用可用帧补齐窗口。 [论文图 3、§3.1、附录 D.1](https://arxiv.org/pdf/2603.15620v3#page=7) · [光流代码](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/PUMA/PUMA/dataloader/gr00t_lerobot/history_flow_utils.py) · [仿真客户端](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/PUMA/examples/Robotwin/eval_files/model2robotwin_interface.py)

Qwen 的输入顺序为历史光流、当前图像、指令、世界查询、动作查询。因果注意力允许后面的动作查询利用前面的世界查询表示。4 个世界查询各对应一个未来采样点。训练时，GroundingDINO 用指令中的目标描述定位未来图像中的物体，SAM 2 把框细化成掩码，冻结的 DINOv2-B/14 提取图像特征，再对掩码内的空间特征做平均池化。预测头根据世界查询的隐藏状态回归这些未来特征，动作查询的隐藏状态由 MLP 映射为一组连续动作。 [论文 §3.2–3.3、附录 B.2](https://arxiv.org/pdf/2603.15620v3#page=8) · [PUMA 模型](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/PUMA/PUMA/model/framework/PUMA.py)

训练结合专家动作的 L1 行为克隆与未来特征的余弦距离，`L = L_action + 0.05 × L_world`。论文的 Qwen3-VL 实验使用 8 张 A100、DeepSpeed ZeRO-2 全参微调，每卡批量 8，最多 100,000 步。公开权重采用相同架构重训，并提供了独立的评测日志。 [论文附录 B.2](https://arxiv.org/pdf/2603.15620v3#page=24) · [作者发布说明](https://github.com/H-EmbodVis/DOMINO/issues/9) · [公开权重和配置](https://huggingface.co/H-EmbodVis/PUMA/tree/176f2029e4f66aff4ae39bb6b020408cbc695e2b)

本机推理使用公开 PUMA 检查点中的 BF16 参数，输入取已经到达的观测和指令，并保留 4 个世界查询。GroundingDINO、SAM 2、DINOv2 及未来特征预测头服务于训练目标，本机推理在加载阶段跳过这些模块。动作头每次返回 16 步、每步 14 维的归一化绝对关节指令。客户端按检查点统计量反归一化，将左右臂各 6 个关节和 1 个夹爪指令转换为仿真顺序，逐步执行并更新历史图像。 [PUMA 仿真客户端](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/PUMA/examples/Robotwin/eval_files/model2robotwin_interface.py) · [本机补丁](../../patches/domino-local.patch)

## RDT-1B 的条件动作扩散

RDT-1B 是约 12 亿参数的双臂扩散策略。输入包括最近两次三视角 RGB、语言指令、当前关节及夹爪状态、动作有效维度掩码与控制频率条件。SigLIP 编码图像，T5-XXL 编码语言。机器人观测和动作经统一的 128 维表示对齐不同硬件上的状态语义。训练时对专家动作序列加噪，模型学习根据观测和带噪序列恢复干净动作。推理从高斯噪声开始，逐步得到一段连续动作，取回 Aloha-AgileX 对应的 14 个关节和夹爪分量。 [RDT 论文 §3、附录 A](https://arxiv.org/abs/2410.07864v2) · [DOMINO 扩散推理](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/RDT/models/rdt_runner.py) · [统一状态映射](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/RDT/configs/state_vec.py)

本机使用 5 步 DPM-Solver 采样，每次预测并执行最多 64 步动作，根据更新后的观测发起下一次推理。三路相机按头部、右腕、左腕送入 RDT，沿用仓库适配器的顺序。RDT 与 SigLIP 位于 GPU，T5-XXL 在 CPU 以 BF16 编码并缓存指令。本机使用官方多机器人预训练检查点直接评测 DOMINO。论文表 16 的 RDT-1B 行使用在 DOMINO 35 项动态任务联合微调过的权重。 [RDT 官方检查点](https://huggingface.co/robotics-diffusion-transformer/rdt-1b) · [仓库 RDT 适配器](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/policy/RDT/deploy_policy.py) · [论文表 3](https://arxiv.org/pdf/2603.15620v3#page=11) · [本机补丁](../../patches/domino-local.patch)

## 闭环评测与得分

评测先用专家筛出可解场景，保存种子和运动参数，再重置场景并把观测及 `unseen` 指令送给策略。策略通过本机 WebSocket 返回动作块，仿真推进后生成下一次观测。回合在完成任务、触发失败条件或达到任务步数上限时结束。部分抓取任务在夹爪接触时停止目标的预设运动，部分任务另有抬升阈值。移动盘任务将盘子作为跟踪目标，配置为接触时继续运动。论文以工作区或视野描述目标越界，公开实现用目标的平面坐标检查任务工作区界限。 [评测主循环](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/script/eval_policy.py) · [场景清单](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/script/episode_manifest.py) · [移动盘任务](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/envs/place_container_plate.py)

- **成功率 SR** 是回合内满足任务成功条件的比例。扶瓶与放盘各有自己的成功判定。 [论文 §2.3、附录 B.2](https://arxiv.org/pdf/2603.15620v3#page=6)
- **路线完成度 RC** 衡量末端执行器与目标终点的距离缩小比例。对每条手臂计算 `1 − d_final / d_initial`，两项距离都参照目标在回合终止时的位置。公开实现将比例裁剪到 `[0, 1]`，处理起始距离接近零的情形，再取双臂中较大的值作为百分制分数。成功回合的 RC 为 100。 [指标实现](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/script/eval_metrics.py)
- **操作得分 MS** 为 RC 乘以处罚因子。目标越界乘 `0.5`，意外碰到每个被计入的杂物乘 `0.8`。越界后若末端已经接近目标，仍可能取得部分分数。 [指标实现](https://github.com/H-EmbodVis/DOMINO/blob/9c94f2d/script/eval_metrics.py)

论文闭环评测每项 100 回合。本机 PUMA 每项评测 5 回合，RDT 每项评测 10 回合。两次运行分别筛选运动场景，种子编号相同的回合可能有不同的运动参数。逐回合数据记录成功判定、终止原因和分数。 [论文附录 B.2](https://arxiv.org/pdf/2603.15620v3#page=24) · [运行产物](ARTIFACTS.md) · [运行方法](REPRODUCE.md)

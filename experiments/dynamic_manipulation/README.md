# 动态物体操作 · DOMINO

把桌面操作扩展到目标物体或放置位置持续移动的场景。动态拦截考察机械臂能否在目标移出工作区之前接触并抓取它。动态跟踪考察机械臂能否在搬运过程中跟上移动的放置目标。实验使用 DOMINO 的 Aloha-AgileX 双臂、干净场景、Level 1 匀速直线运动，目标速度上限为 0.1 m/s。[DOMINO 论文 v3](https://arxiv.org/abs/2603.15620v3) · [上游实现](https://github.com/H-EmbodVis/DOMINO/tree/9c94f2d3a700fff3b65f041df4038d497139ed1f)

[![PUMA 与 RDT-1B 的动态抓瓶与移动盘放置仿真](media/dynamic-objects.gif)](media/dynamic-objects.mp4)

左列展示 PUMA 成功回合，右列展示 RDT-1B 零样本失败回合。上排是抓取移动瓶子，下排是把容器放到移动的盘子上。预览为 2 倍速。四条原速录像从回合开始录到评测终止。两次运行分别筛选了场景，即使种子编号相同，运动参数也可能不同。

| 场景 | PUMA | RDT-1B |
| --- | --- | --- |
| 抓取移动的瓶子 | [完整 MP4](media/puma-adjust-bottle-seed-100000.mp4) | [完整 MP4](media/rdt-1b-adjust-bottle-seed-100000.mp4) |
| 跟踪移动的盘子并放上容器 | [完整 MP4](media/puma-place-container-plate-seed-100000.mp4) | [完整 MP4](media/rdt-1b-place-container-plate-seed-100000.mp4) |

[下载 PUMA 全部 25 段录像](media/puma-all-rollouts.zip) · [下载 RDT-1B 全部 50 段录像](media/rdt-1b-all-rollouts.zip)

## 五项闭环实测

SR 为成功率，MS 为 DOMINO 操作得分。PUMA 使用作者以同架构重训发布的 DOMINO 35 项动态任务检查点，每项评测 5 回合。RDT-1B 使用其官方多机器人预训练权重进行 DOMINO 零样本评测，每项 10 回合。论文表 16 的 RDT-1B 使用 DOMINO 动态任务联合微调权重，每项 100 回合。[PUMA 权重发布说明](https://github.com/H-EmbodVis/DOMINO/issues/9) · [RDT-1B 预训练权重](https://huggingface.co/robotics-diffusion-transformer/rdt-1b) · [论文表 16](https://arxiv.org/pdf/2603.15620v3#page=37)

| 任务 | 会动的物体 | PUMA 成功回合 / MS | RDT-1B 成功回合 / MS |
| --- | --- | ---: | ---: |
| `adjust_bottle` | 瓶子 | 2/5 · 66.59 | 0/10 · 0.00 |
| `handover_mic` | 麦克风 | 1/5 · 38.46 | 0/10 · 0.00 |
| `hanging_mug` | 杯子 | 2/5 · 60.51 | 0/10 · 0.00 |
| `move_can_pot` | 酱罐，放到锅旁 | 0/5 · 35.17 | 0/10 · 0.00 |
| `place_container_plate` | 作为放置目标的盘子 | 3/5 · 63.13 | 0/10 · 0.00 |
| **五项平均** | | **8/25（32.0%）· 52.77** | **0/50（0.0%）· 0.00** |

RDT-1B 的 50 个回合都由评测器判为运动目标越出工作区。扶瓶的示例里，瓶子滑到画面边缘前，抽查帧未见夹爪到达瓶子附近。移动盘的示例里，容器留在原处，盘子先越界。RDT-1B 与 SigLIP 以 GPU BF16 运行，T5-XXL 以 CPU BF16 编码指令。127 次动作块推理的中位数为 375.4 ms，P95 为 508.8 ms。模型的 PyTorch 显存分配峰值为 3.22 GiB。PUMA 整卡评测峰值为 14.05 GiB。硬件为 RTX 5060 Ti 16 GB。

[复现步骤](REPRODUCE.md) · [逐回合数据与来源](ARTIFACTS.md) · [许可与署名](../../ATTRIBUTION.md)

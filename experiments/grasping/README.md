# 机械臂抓取仿真

## 桌面薄件抓取

这两个任务在 ManiSkill 的 Panda 模型上使用位置控制和物理接触。物体及夹具用程序化几何体建模。控制器读取仿真中的目标初始位姿，再用逆运动学生成接近、夹紧、抬升和放置动作。

| 任务 | 场景 | 验收条件 |
| --- | --- | --- |
| `card_extract` | 从卡槽拔取蓝色工件，旁边放置一张橙色干扰卡 | 双指夹持时，卡片保持竖直且抬升至少 85 mm |
| `module_to_tray` | 从托台抓起蓝色传感器模块并归位至右侧托盘 | 模块曾被夹持并抬升至少 85 mm，松夹后平放在托盘内并静止 |

两项任务都要求干扰件的末态位移小于 12 mm。种子 20–24 改变目标的初始 X 位置，偏移范围为 ±5 mm。每项任务 5 次均通过，拼接录像使用种子 20。[拼接 MP4](results/desktop.mp4) · [逐次结果](results/desktop-trials.json) · [任务代码](desktop.py)

在仓库根目录用 [ManiSkill 环境](../../REPRODUCE.md) 运行。加入 `--record` 需配置同一指南中的离屏渲染环境。

```bash
python -m experiments.grasping.desktop --seeds 20 21 22 23 24 \
  --output-dir runs/desktop-grasps

python -m experiments.grasping.desktop --seeds 20 --record \
  --output-dir runs/desktop-grasps-video
```

## VLABench 抓取任务复现

录像使用 VLABench 的 Franka Panda、MuJoCo 场景和专家技能序列。任务结果取自回合的最终成功条件。图书录像来自带本地兼容性和专家技能修正的 VLABench 工作副本。源码版本和任务编号可用于定位原基准。[VLABench 固定提交](https://github.com/OpenMOSS/VLABench/tree/cf588fe60c0c7282174fe979f5913170cfe69017) · [VLABench 环境与资产安装](https://github.com/OpenMOSS/VLABench/blob/cf588fe60c0c7282174fe979f5913170cfe69017/QuickStart.md)

| 类别 | 任务 | 种子 | 最终成功条件 |
| --- | --- | ---: | --- |
| 图书 | `select_book` | 43 | 指定书名的书离开原书架 |
| 图书 | `select_book_spatial` | 1042 | 顶层第二本书离开原书架 |
| 图书 | `book_rearrange` | 5043 | 目标书均在书架内且沿 X 轴按指定顺序排列 |
| 试管 | `select_chemistry_tube` | 42 | 指定标签的试管离开原支架 |
| 试管 | `select_chemistry_tube_spatial` | 43 | 第二行第四列的试管离开原支架 |
| 水果 | `select_fruit` | 42 | 指定的苹果位于餐盘内 |
| 水果 | `select_fruit_spatial` | 43 | 指定托盘中的橙子满足餐盘容纳条件 |
| 台球 | `select_billiards` | 42 | 1 号全色球进入任一球袋的容纳范围 |
| 台球 | `select_billiards_spatial` | 43 | 10 号花球进入右侧中袋的容纳范围 |

图书拼接中排序片段用 2 倍速，单独录像保留原速。[图书拼接 MP4](results/books.mp4) · [排序原速 MP4](results/book_rearrange.mp4) · [图书运行记录](results/books.json)

两段试管录像使用固定视角，各自展示实际夹取及提离支架。任务记录保留初态和终态的 `NotContainCondition`。[试管拼接 MP4](results/tubes.mp4) · [试管运行记录](results/tubes.json)

水果任务分别展示按名称选择和按容器位置选择。两次回合结束时，指定水果均满足餐盘的 `ContainCondition`。橙子回合在该条件触发时结束，末帧仍处于餐盘上方。[水果拼接 MP4](results/fruit.mp4) · [水果运行记录](results/fruit.json)

台球任务分别演示任选球袋和指定球袋。两个回合均完成夹取与放置，目标球通过原任务的 `ContainCondition` 判定。[台球拼接 MP4](results/billiards.mp4) · [台球运行记录](results/billiards.json)

### 录制专家回合

在安装好 VLABench 及其资产的环境中，从本仓库的根目录执行。脚本启动指定任务，运行上游专家技能，并将固定视角 MP4、初始场景配置和逐阶段成功条件写入新的输出目录。水果和台球的运行记录包含种子和相机编号。[录制脚本](record_vlabench.py)

```bash
MUJOCO_GL=osmesa OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  python -m experiments.grasping.record_vlabench \
  --checkout ../VLABench --task select_fruit --seed 42 --camera 0 \
  --output-dir runs/vlabench/apple-42
```

## 视频拼接

[`assemble_category`](montage.py) 将同一类别的片段按给定顺序并排输出为 MP4 和循环 GIF。采用同步起播，较短的片段停在末帧。拼接需要 FFmpeg、FFprobe 和 Pillow。

```python
from pathlib import Path
from experiments.grasping.montage import assemble_category

recordings = Path("runs/desktop-grasps-video")
assemble_category("desktop", Path("runs/grasping-montages"), [
    ("Extract access card", recordings / "card_extract-20.mp4"),
    ("Sensor module to tray", recordings / "module_to_tray-20.mp4"),
])
```

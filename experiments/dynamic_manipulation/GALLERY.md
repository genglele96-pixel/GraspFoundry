# 16 项动态操作录像

按 4×4 视频从左到右、从上到下排列。所有回合采用 Aloha-AgileX、干净场景、Level 1 和速度上限 0.1 m/s。PUMA 片段来自五项闭环实测，专家片段由 DOMINO 专家规划和同步动态回放生成，每条均通过任务成功检查。专家示范用于展示场景和轨迹，不计入 PUMA 或 RDT-1B 评测成绩。所有链接均为独立的原速录像。[视频索引与校验值](media/gallery.csv) · [论文附录 B 的任务分类](https://arxiv.org/pdf/2603.15620v3#page=23)

| 格位 | 任务 | 运动物体 | 类别 | 动作来源 | 种子 | 原速录像 |
| ---: | --- | --- | --- | --- | ---: | --- |
| 01 | 截获并扶正瓶子 · `adjust_bottle` | 瓶子 | 动态拦截 | PUMA | 100000 | [MP4](media/puma-adjust-bottle-seed-100000.mp4) |
| 02 | 双臂交接麦克风 · `handover_mic` | 麦克风 | 动态拦截 | PUMA | 100004 | [MP4](media/gallery/02-handover-mic.mp4) |
| 03 | 抓取并挂上杯子 · `hanging_mug` | 马克杯 | 动态拦截 | PUMA | 100000 | [MP4](media/gallery/03-hanging-mug.mp4) |
| 04 | 放容器到移动盘 · `place_container_plate` | 盘子 | 动态跟踪 | PUMA | 100000 | [MP4](media/puma-place-container-plate-seed-100000.mp4) |
| 05 | 移罐到锅旁 · `move_can_pot` | 酱罐 | 动态拦截 | 专家规划 | 2 | [MP4](media/gallery/05-move-can-pot.mp4) |
| 06 | 抓取移动滚筒 · `grab_roller` | 滚筒 | 动态拦截 | 专家规划 | 0 | [MP4](media/gallery/06-grab-roller.mp4) |
| 07 | 双臂交接方块 · `handover_block` | 方块 | 动态拦截 | 专家规划 | 1 | [MP4](media/gallery/07-handover-block.mp4) |
| 08 | 抓取并摇晃瓶子 · `shake_bottle` | 瓶子 | 动态拦截 | 专家规划 | 0 | [MP4](media/gallery/08-shake-bottle.mp4) |
| 09 | 抓罐并放进篮子 · `place_can_basket` | 罐子 | 动态拦截 | 专家规划 | 0 | [MP4](media/gallery/09-place-can-basket.mp4) |
| 10 | 抓取并转动二维码 · `rotate_qrcode` | 二维码立牌 | 动态拦截 | 专家规划 | 3 | [MP4](media/gallery/10-rotate-qrcode.mp4) |
| 11 | 用锤敲击移动方块 · `beat_block_hammer` | 方块 | 动态跟踪 | 专家规划 | 2 | [MP4](media/gallery/11-beat-block-hammer.mp4) |
| 12 | 空杯放到移动杯垫 · `place_empty_cup` | 杯垫 | 动态跟踪 | 专家规划 | 0 | [MP4](media/gallery/12-place-empty-cup.mp4) |
| 13 | 按响移动铃铛 · `click_bell` | 铃铛 | 动态跟踪 | 专家规划 | 0 | [MP4](media/gallery/13-click-bell.mp4) |
| 14 | 按下移动闹钟 · `click_alarmclock` | 闹钟 | 动态跟踪 | 专家规划 | 0 | [MP4](media/gallery/14-click-alarmclock.mp4) |
| 15 | 按压移动订书机 · `press_stapler` | 订书机 | 动态跟踪 | 专家规划 | 1 | [MP4](media/gallery/15-press-stapler.mp4) |
| 16 | 在移动目标上盖章 · `stamp_seal` | 盖章目标 | 动态跟踪 | 专家规划 | 1 | [MP4](media/gallery/16-stamp-seal.mp4) |

[拼接 MP4](media/domino-16.mp4) · [生成步骤](REPRODUCE.md) · [方法和仿真配置](METHOD.md)

# DOMINO 动态操作复现

五个任务沿用论文图 4 的选择，使用 Aloha-AgileX、Level 1、运动系数 0.1 和 `unseen` 指令。PUMA 使用作者公开的 DOMINO 微调权重。RDT-1B 使用官方预训练权重进行零样本评测。论文表 16 的 RDT-1B 经过 DOMINO 35 个动态任务联合微调。 [论文 v3](https://arxiv.org/pdf/2603.15620v3) · [PUMA 发布说明](https://github.com/H-EmbodVis/DOMINO/issues/9) · [RDT-1B 模型卡](https://huggingface.co/robotics-diffusion-transformer/rdt-1b)

## 获取代码

在包含本说明的主题目录执行。后续命令均在新建的 `DOMINO` 目录执行。

```bash
DOMINO_PATCH="$(realpath ../../patches/domino-local.patch)"
git clone https://github.com/H-EmbodVis/DOMINO.git DOMINO
cd DOMINO
git checkout 9c94f2d3a700fff3b65f041df4038d497139ed1f
git apply --check "$DOMINO_PATCH"
git apply "$DOMINO_PATCH"
```

## 安装仿真和推理环境

已有可用仿真环境时，可直接将 `DOMINO_PYTHON` 设为它的 Python 可执行文件。实测配置为 Linux、Python 3.10、RTX 5060 Ti 16 GB、CUDA 12.8、PyTorch 2.7.1 cu128、SAPIEN 3.0.0b1、MPlib 0.2.1 和 CuRobo v0.7.8。复核时将发布补丁应用到固定提交的干净副本，复用已安装的环境、资产和权重。RDT-1B 通过 BF16 输入输出检查，PUMA 完成一个固定场景的扶瓶回合。以下从空环境开始的整套安装流程尚未作端到端验证。 [DOMINO 安装说明](https://github.com/H-EmbodVis/DOMINO/tree/9c94f2d#11-installation-steps) · [CuRobo v0.7.8](https://github.com/NVlabs/curobo/tree/d64c4b005459db10c5dd867d8b30a87d5bda9bdb)

安装 NVIDIA 驱动和 CUDA 12.8 工具链，确保 `nvcc` 在 PATH 中。Ubuntu/Debian 可用 `sudo apt install libvulkan1 mesa-vulkan-drivers vulkan-tools ffmpeg unzip build-essential` 安装系统包。以下安装使用已有的 Conda。

```bash
conda create -n domino python=3.10 pip -y
conda activate domino
python -m pip install --index-url https://download.pytorch.org/whl/cu128 \
  torch==2.7.1 torchvision==0.22.1
# 保留上游模拟器依赖并替换 PyTorch 2.4.1 版本约束。
sed -E '/^torch(==|$)/d; /^torchvision(==|$)/d' script/requirements.txt \
  > /tmp/domino-sim-requirements.txt
python -m pip install -r /tmp/domino-sim-requirements.txt \
  'numpy<2' 'opencv-python==4.10.0.84' 'websockets==15.0.1' \
  msgpack 'omegaconf==2.3.0' 'accelerate==1.5.2' setuptools-scm wheel ninja
# 应用上游安装脚本对 SAPIEN 和 MPlib 的修补。
sed -n '/^echo "Adjusting code in sapien/,/^echo "Installing Curobo/{ /^echo "Installing Curobo/d; p; }' \
  script/_install.sh | bash -e
git clone https://github.com/NVlabs/curobo.git envs/curobo
git -C envs/curobo checkout d64c4b005459db10c5dd867d8b30a87d5bda9bdb
python -m pip install -e envs/curobo --no-build-isolation
export DOMINO_PYTHON="$CONDA_PREFIX/bin/python"
bash script/_download_assets.sh
```

```bash
conda create -n domino-puma python=3.10 pip -y
conda activate domino-puma
python -m pip install --index-url https://download.pytorch.org/whl/cu128 \
  torch==2.7.1 torchvision==0.22.1
python -m pip install -r policy/PUMA/requirements-local-inference.txt
export PUMA_PYTHON="$CONDA_PREFIX/bin/python"

conda create -n domino-rdt python=3.10 pip -y
conda activate domino-rdt
python -m pip install --index-url https://download.pytorch.org/whl/cu128 \
  torch==2.7.1 torchvision==0.22.1
python -m pip install -r policy/RDT/requirements-local-inference.txt
export RDT_PYTHON="$CONDA_PREFIX/bin/python"
export HF_CLI="$CONDA_PREFIX/bin/hf"
```

## 获取公开模型

PUMA 从发布检查点读取参数，从 Qwen3-VL Action 仓库读取配置、分词器和图像处理配置。RDT 的 T5-XXL 编码器默认放在 CPU。下面三组 RDT 文件合计约 50.5 GB。 [PUMA](https://huggingface.co/H-EmbodVis/PUMA) · [Qwen3-VL Action](https://huggingface.co/StarVLA/Qwen3-VL-4B-Instruct-Action) · [SigLIP](https://huggingface.co/google/siglip-so400m-patch14-384) · [T5-XXL](https://huggingface.co/google/t5-v1_1-xxl)

```bash
"$HF_CLI" download H-EmbodVis/PUMA \
  --revision 176f2029e4f66aff4ae39bb6b020408cbc695e2b \
  --include 'checkpoints/steps_100000_pytorch_model.pt' config.yaml config.full.yaml dataset_statistics.json \
  --local-dir policy/PUMA/playground/PUMA
"$HF_CLI" download StarVLA/Qwen3-VL-4B-Instruct-Action \
  --revision c41500cf1d287cd79e9f6602f419937b05048bd8 \
  --include '*.json' '*.txt' '*.jinja' \
  --exclude 'model.safetensors.index.json' \
  --local-dir policy/PUMA/playground/Pretrained_models/Qwen3-VL-4B-Instruct-Action

"$HF_CLI" download robotics-diffusion-transformer/rdt-1b \
  --revision eb09036cc64ca4945051acbd1bd581d30a1d7711 \
  --include config.json pytorch_model.bin --local-dir policy/RDT/local_weights/rdt-1b
"$HF_CLI" download google/siglip-so400m-patch14-384 \
  --revision 9fdffc58afc957d1a03a25b10dba0329ab15c2a3 \
  --include config.json preprocessor_config.json model.safetensors \
  --local-dir policy/RDT/local_weights/siglip-so400m-patch14-384
"$HF_CLI" download google/t5-v1_1-xxl \
  --revision 3db67ab1af984cf10548a73467f0e5bca2aaaeb2 \
  --include config.json pytorch_model.bin spiece.model special_tokens_map.json tokenizer_config.json \
  --local-dir policy/RDT/local_weights/t5-v1_1-xxl
```

## 运行评测

```bash
bash eval_local.sh adjust_bottle 1
bash reproduce_puma.sh 5 0 puma_v3_fig4_level1_5
bash reproduce_rdt.sh --smoke
bash reproduce_rdt.sh
```

PUMA 单任务参数依次为任务名、回合数、种子编号和任务配置。五任务脚本参数依次为每项回合数、种子编号和运行名。RDT 固定每项 10 回合，默认种子编号为 0。两个五任务脚本各自保存场景清单、视频、指标及报告，路径为 `eval_result/reproduction/<运行名>/`。需要对齐场景时，先运行 PUMA 10 回合版本，然后将它的 `manifests/` 目录复制到 RDT 运行目录再开始评测。

通过 `PUMA_GPU_ID` 和 `RDT_GPU_ID` 选择 GPU。可用 `PUMA_CKPT` 替换 PUMA 检查点，用 `RDT_CHECKPOINT`、`RDT_TEXT_ENCODER` 和 `RDT_VISION_ENCODER` 引用已有 RDT 权重。用于论文比分对照的 PUMA 发布日志可从 Hugging Face 下载至 PUMA 运行目录的 `reference/released_checkpoint_log.csv`，再运行 `python script/summarize_puma_reproduction.py <运行目录> --episodes 5` 刷新汇总。 [PUMA 发布日志](https://huggingface.co/H-EmbodVis/PUMA/blob/176f2029e4f66aff4ae39bb6b020408cbc695e2b/log/log.csv)

## 许可证

DOMINO 根许可证和公开 PUMA 检查点为 Apache 2.0。RDT 上游代码及公开检查点采用 MIT。Google SigLIP 与 T5-XXL 模型卡标注 Apache 2.0。补丁保留原代码中的版权声明。 [DOMINO](https://github.com/H-EmbodVis/DOMINO/blob/main/LICENSE) · [PUMA](https://huggingface.co/H-EmbodVis/PUMA) · [RDT](https://github.com/thu-ml/RoboticsDiffusionTransformer/blob/main/LICENSE) · [SigLIP](https://huggingface.co/google/siglip-so400m-patch14-384) · [T5-XXL](https://huggingface.co/google/t5-v1_1-xxl)

## 生成专家演示与拼接

在应用补丁的 DOMINO 目录运行以下命令。配置继承 `demo_clean_dynamic`，每项只采集一个成功回合。采集器会尝试候选种子，保存通过检查的专家规划，再同步回放物体轨迹和双臂动作，输出每回合 HDF5 与头部相机 MP4。

```bash
sed 's/^episode_num:.*/episode_num: 1/' task_config/demo_clean_dynamic.yml \
  > task_config/demo_smoke_dynamic.yml
"$DOMINO_PYTHON" script/collect_data.py move_can_pot demo_smoke_dynamic
```

输出位于 `data/move_can_pot/demo_smoke_dynamic/`。任务清单记录了发布片段所用种子。规划器筛选及物理复位可能因运行环境而变化。[16 项任务清单](GALLERY.md)

可直接用已收录的 16 段录像重建拼接。在 GraspFoundry 根目录使用带 Pillow 的 Python，并安装 FFmpeg、libx264 与 Noto Sans CJK 中文字体。

```bash
python scripts/build_domino_montage.py experiments/dynamic_manipulation/media/gallery.csv \
  --mp4 /tmp/domino-16.mp4 --gif /tmp/domino-16.gif
```

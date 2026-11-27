# 复现指南

本合集在 Ubuntu 26.04 WSL2 和 Python 3.12.16 上验证，使用 CPU PhysX 仿真和 Mesa Lavapipe 离屏渲染。以下命令从本合集的根目录开始，在同一个 Bash 会话中执行。

## 安装固定版本

克隆 ManiSkill v3.0.1 的固定提交并应用补丁。补丁修正 Panda Stick 向父类传递构造参数的方式，使内置的 DrawTriangle 和 DrawSVG 规划器可以运行。[ManiSkill v3.0.1](https://github.com/mani-skill/ManiSkill/tree/v3.0.1)

```bash
maniskill_collection_dir="$PWD"
maniskill_upstream_dir="$maniskill_collection_dir/../ManiSkill-v3.0.1"
git clone --depth 1 --branch v3.0.1 https://github.com/mani-skill/ManiSkill.git "$maniskill_upstream_dir"
git -C "$maniskill_upstream_dir" checkout --detach a4a4f9272ad64b1564035874b605ceb687b63ed8
git -C "$maniskill_upstream_dir" apply "$maniskill_collection_dir/patches/panda-stick-init.patch"

conda create -n maniskill-repro python=3.12 pip -y
conda activate maniskill-repro
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cu118
python -m pip install -r "$maniskill_collection_dir/requirements-reproduction.txt" -e "$maniskill_upstream_dir"
python -m pip check
```

固定依赖包含 MPlib 0.1.1 兼容的 NumPy 1.26.4。合集使用 PyTorch 2.7.1 的 CUDA 11.8 构建验证，PyTorch 的 CPU 构建尚未验证。[ManiSkill 的 NumPy 兼容性讨论](https://github.com/mani-skill/ManiSkill/issues/1100) · [PyTorch 历史版本](https://pytorch.org/get-started/previous-versions/)

## 配置离屏渲染

WSL2 使用单独的 Conda 前缀安装 Mesa Lavapipe 26.2.1，并在当前 shell 指定 Vulkan ICD。Ubuntu 自带的 26.0.8 在本机缺少 SAPIEN 所需的 `VK_KHR_external_semaphore_fd`。原生 Linux 也可使用下面的软件渲染配置。[ManiSkill 的 Vulkan 安装说明](https://maniskill.readthedocs.io/en/latest/user_guide/getting_started/installation.html#vulkan)

```bash
maniskill_mesa_prefix="$HOME/.local/share/maniskill-repro-lavapipe"
conda create -y -p "$maniskill_mesa_prefix" --override-channels -c conda-forge 'mesa-lavapipe==26.2.1'
export VK_DRIVER_FILES="$maniskill_mesa_prefix/share/vulkan/icd.d/lvp_icd.x86_64.json"
export VK_ICD_FILENAMES="$VK_DRIVER_FILES"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2
unset DISPLAY WAYLAND_DISPLAY
```

装有 `vulkaninfo` 时可运行 `vulkaninfo --summary`，确认设备是 `llvmpipe` 且驱动版本为 Mesa 26.2.1。在原生 Linux 上，若单独试用 ManiSkill 的 GPU 渲染示例，可用下面的命令检查系统 Vulkan 驱动枚举到的设备。

```bash
env -u VK_DRIVER_FILES -u VK_ICD_FILENAMES -u DISPLAY -u WAYLAND_DISPLAY vulkaninfo --summary
```

## 下载机器人资产

将 xArm6 和 ANYmal C 的官方资产放到专用目录。ManiSkill 会在 `MS_ASSET_DIR` 下创建 `data/`。只运行下面的 Panda PickCube 示例时可跳过这一步。

```bash
export MS_ASSET_DIR="$HOME/.local/share/maniskill-repro-assets"
mkdir -p "$MS_ASSET_DIR/data"
python -m mani_skill.utils.download_asset xarm6
python -m mani_skill.utils.download_asset anymal_c
```

## 运行运动规划与基线回放

以下示例使用选定的种子 2 重新生成 Panda PickCube。运行其他规划任务时，从结果表查询 `task`、`robot_variant` 和 `seed`，再传给 `--task`、`--robot` 和 `--start-seed`。`--output-dir` 指向新路径，便于保留合集根目录 `planned/` 中的原始结果。[结果表](results.csv)

```bash
maniskill_output_dir="$(mktemp -d "${TMPDIR:-/tmp}/maniskill-repro.XXXXXX")"
python "$maniskill_collection_dir/scripts/run_motionplanning.py" \
  --robot panda --task PickCube-v1 --start-seed 2 --attempts 1 \
  --output-dir "$maniskill_output_dir/planned"
```

用 ManiSkill 自带的回放命令检查新生成的 PickCube 动作。HDF5 旁边的同名 JSON 提供任务配置和重置参数。

```bash
python -m mani_skill.trajectory.replay_trajectory \
  --traj-path "$maniskill_output_dir/planned/panda/PickCube-v1/trajectory.h5" \
  --sim-backend physx_cpu --count 1 --obs-mode state --use-first-env-state
```

合集保留了内置规划器的完整动作序列。部分序列在任务默认步数上限之后才达成目标。查询 `first_success_step`、`default_step_limit` 和 `success_within_default_limit` 可判断每条轨迹在默认回合内的结果。[结果表](results.csv)

### xArm6 PlugCharger 的录像

`planned/xarm6/PlugCharger-v1/` 的轨迹由官方规划器在关闭渲染时生成，附带视频根据轨迹保存的逐步环境状态离屏渲染。可以对该 HDF5 再执行一次状态回放，生成脚本默认的 512×384 视频。

```bash
python "$maniskill_collection_dir/scripts/replay_demo.py" \
  "$maniskill_collection_dir/planned/xarm6/PlugCharger-v1/trajectory.h5" \
  --episode 0 --method states \
  --output "$maniskill_output_dir/xarm6-plugcharger-states"
```

## 回放官方示范

回放源清单列出每条复现所用的固定数据集版本、HDF5 和 JSON 下载地址、SHA-256 校验值与回合 ID。以下示例下载并校验文件，然后回放 PokeCube 的第 210 号回合。复现其他回合时，可从表中选择对应的文件地址、校验值和回合 ID。[回放源清单](replay_sources.csv) · [ManiSkill 官方示范数据集](https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations)

```bash
maniskill_source_dir="$maniskill_output_dir/source"
maniskill_pokecube_url='https://huggingface.co/datasets/haosulab/ManiSkill_Demonstrations/resolve/d674485bbffdd533914e52d272fdda34c0515608/demos/PokeCube-v1/rl'
maniskill_pokecube_file='trajectory.none.pd_ee_delta_pos.physx_cuda'
mkdir -p "$maniskill_source_dir"
curl -fL "$maniskill_pokecube_url/$maniskill_pokecube_file.h5" -o "$maniskill_source_dir/$maniskill_pokecube_file.h5" &&
curl -fL "$maniskill_pokecube_url/$maniskill_pokecube_file.json" -o "$maniskill_source_dir/$maniskill_pokecube_file.json" &&
(
  cd "$maniskill_source_dir" &&
  sha256sum --check <<'SHA256'
4561a6e53f6a8fa312f58c6a1b25e2df3d6883ee54e60bc70e3d730d97a2652b  trajectory.none.pd_ee_delta_pos.physx_cuda.h5
2d800e6871ef90d61ad21ac7ed9b983366eba4da0876231bd41e13945ddfee10  trajectory.none.pd_ee_delta_pos.physx_cuda.json
SHA256
) &&
  python "$maniskill_collection_dir/scripts/replay_demo.py" \
    "$maniskill_source_dir/$maniskill_pokecube_file.h5" \
    --episode 210 --method actions \
    --output "$maniskill_output_dir/replay/PokeCube-v1"
```

该脚本先恢复官方轨迹的初始环境状态，再使用 CPU 仿真逐步执行原始动作，记录到本次回放首次成功为止。合集根目录的 `replay/` 存放已验证的回放结果。

# GuoBaoCanvas · 短剧画布 安装与运行手册

> 当前版本 **V0.3** · 每次发布改了什么见 [CHANGELOG.md](CHANGELOG.md)

> 目标读者：一台刚装好 Windows、什么都没配的新电脑。
> 照这份文档做完，双击 `启动画布.bat` 就能在浏览器里打开画布。

---

## 0. 这是个什么东西

一个本地运行的**短剧创作工作台**，默认地址 `http://127.0.0.1:8766`：

- 管理「集 / 角色 / 场景 / 镜头」的文案、参考图、提示词；
- 场景卡能一键换机位：勾几个方位就出几张图，**每个方位一张场景卡**（正面 / 背面 / 左侧…），镜头里勾哪张用哪张，一镜里正反打不用拆镜；
- 把参数拼成 ComfyUI 工作流，由 **ComfyUI** 真正跑模型出图 / 出片；
- 画布自己**不跑模型、不占显存**，它只是驾驶舱。

所以需要两块东西：

| 组件 | 作用 | 谁提供 |
|---|---|---|
| 画布 | 界面 + 数据 + 拼工作流 | 你正在看的这个项目 |
| ComfyUI | 真正加载模型、渲染 | 需要另外装 |

两边默认端口：画布 **8766**，ComfyUI **8188**。

---

## 1. 开工前的清单

| 项 | 要求 | 说明 |
|---|---|---|
| 系统 | Windows 10 / 11 64 位 | 启动脚本是 `.bat`，Linux / macOS 没有现成脚本 |
| Python | **可以不装** | 优先用 ComfyUI 自带的 Python；找不到时 `安装依赖.bat` 会问一次 ComfyUI 路径，实在没有才自动装一个 |
| ComfyUI | **0.42.1 或更新** | 太老的版本缺 H3 官方节点（`MiniMaxH3*`），升级 ComfyUI 即可 |
| 自定义节点 + 模型 | **一个「必备组件」包**（见第 5、6 步） | 网盘下载，双击一键部署，含节点和三套权重 |
| 显卡档位 | 8–12 GB 用轻量包 / 16 GB 以上用高配包 | 选错包跑不动，见 6.1 |
| 显卡 | 建议 **24 GB 显存** | 16 GB 勉强，8 GB 要换低显存档（见 6.1） |
| git | 可选 | 只影响怎么拿代码：装了可以 `git clone` / `git pull`，没装就下载 ZIP。部署组件包不需要 git |

---

## 2. 第 1 步：把代码放到一个目录

仓库有两个地方，同一份代码，国内选 Gitee 会快很多：

| 平台 | 地址 | 说明 |
| --- | --- | --- |
| GitHub | <https://github.com/Aihuguobao/GuoBaoCanvas> | 主仓；每次推送两边同时更新 |
| Gitee | <https://gitee.com/AiHuGuoBao/GuoBaoCanvas> | 和 GitHub 同一份代码，国内拉取快 |

有两种方式，任选一种。

### 方式一：下载压缩包，不需要安装 git

1. 打开上面任意一个地址
2. 点 **Code → Download ZIP**；Gitee 是「克隆/下载」→「下载 ZIP」，下载前需要登录账号
3. 解压到**不含中文和空格**的目录，比如在某个盘的根目录下建一个 `GuoBaoCanvas` 文件夹（路径里有中文或空格，模型和 ffmpeg 会出问题）

### 方式二：用 git 克隆，以后升级只需一条命令

1. 电脑上没有 git 时先安装：https://git-scm.com/download/win，安装过程中保持默认选项即可
2. 打开准备存放画布的文件夹，在空白处点右键，选择 **Git Bash Here**
3. 在弹出的窗口里执行：

```bat
git clone https://gitee.com/AiHuGuoBao/GuoBaoCanvas.git GuoBaoCanvas
```

连不上 Gitee 时，把地址换成 `https://github.com/Aihuguobao/GuoBaoCanvas.git`。

压缩包方式没有 `.git`，升级时需要重新下载并覆盖；用 git 的以后在目录里执行 `git pull` 即可。
两种方式都不会覆盖 `projects` 和 `出片` 里已有的内容。

目录里应该能看到：

```
GuoBaoCanvas\
├── 启动画布.bat        ← 双击这个
├── 关闭画布.bat
├── 安装依赖.bat        ← 一键装 Python 依赖
├── requirements.txt    ← Python 依赖清单
├── canvas\             ← 画布后端 + 前端
├── core\  steps\  engines\  styles\
├── tools\              ← 启动器 / 关服 / 目录选择 / 依赖安装
└── projects\           ← 你的集（首次运行后才有内容）
```

**路径建议纯英文、别太长**（例如 D 盘根目录下的 `GuoBaoCanvas`）。
中文路径 Python 本身能读，但 `pip`、个别节点脚本在中文路径上偶发怪问题，能避就避。

---

## 3. 第 2 步：确认 Python

**装了 ComfyUI 的人，这一步什么都不用做。** 画布默认直接用 ComfyUI 整合包里的那份 Python，
不需要另装一个。查询顺序：

1. 画布目录下的 `comfy-root.txt`
2. `settings.json` 里的 `comfy.root`
3. 画布上一级的 `python\python.exe`
4. PATH 上的 `python`
5. `py` 启动器

只有以上都没有时，才会去装一个独立的 Python。你机器上本来就有 Python 也行，直接用。

> 画布**不需要** CUDA、torch、GPU。显卡那些是 ComfyUI 自己的环境，别混在一起。

---

## 4. 第 3 步：装 Python 依赖

**最省事：双击 `安装依赖.bat`。**

它按第 2 步的顺序找解释器，找到 ComfyUI 自带的那份就直接往它里面装依赖。
一个都没找到时会先问你一次 ComfyUI 文件夹路径，把答案记进 `comfy-root.txt` 再找一遍；
还是没有，才自动下载官方 Python 3.12 静默安装（按当前用户装，不需要管理员权限，自带 pip）。

随后自动执行 `pip install -r requirements.txt`，默认源失败会换清华 / 阿里镜像重试。
装完窗口会停住，告诉你成功还是还缺什么。

手动方式——在项目目录下开 cmd：

```bat
cd /d <项目目录>
python -m pip install -r requirements.txt
```

国内下载慢就换源：

```bat
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

`requirements.txt` 里就这几样版本写的是下限：

| 包 | 用在哪 |
|---|---|
| fastapi / uvicorn / pydantic / python-multipart | 画布 Web 服务 |
| numpy / opencv-python / Pillow | 拼图、缩放、封面 |
| websockets | 连 ComfyUI 收进度 |
| imageio-ffmpeg | 抽视频末帧 / 封面 |

验证：

```bat
python -c "import fastapi, uvicorn, cv2, PIL, numpy, websockets, imageio_ffmpeg; print('deps ok')"
```

打印 `deps ok` 就算过。

> 如果双击启动时窗口提示 **「缺 Python 依赖：fastapi, ...」**，就是这一步没做，或者你机器上有好几个 Python、装到了另一个上面。提示里会给出**该用哪个解释器**执行 pip，照抄即可。

---

## 5. 第 4 步：装 ComfyUI

- 用 **0.42.1 或更新**。体检提示缺 `MiniMaxH3*` 节点不是节点包的问题，是 ComfyUI 太老。
- 随便用哪种发行版：ComfyUI 官方桌面版 / 官方便携包 / 秋葉整合包都行。
  官方下载页：<https://www.comfy.org/download>
- 装完先确认 ComfyUI 自己能打开：浏览器访问 `http://127.0.0.1:8188` 有界面。
- **画布只认端口 8188**；如果你改过 ComfyUI 端口，在画布设置页的「服务地址」里填新的。

---

## 6. 第 5、6 步：装节点和模型 —— 用「必备组件」包，一步搞定

> **解压 → 双击 `一键部署.bat` → 选 ComfyUI 目录 → 完事。**

### 6.1 下载组件包

**百度网盘**：<https://pan.baidu.com/s/1LbQOaOCKMBJEwvgbTGxcPQ?pwd=moka>　提取码：**moka**

包名里的「轻量 / 高配」指的是**跑得动的显卡档位**，先看你的显存再挑：

| 包 | 出片主模型 | 文本编码器 | 适合的显卡 |
|---|---|---|---|
| `必备组件-轻量` | W4A8（11.68 GB） | 4B + ClipProj 投影 | **8–12 GB 显存** |
| `必备组件-高配` | int8（19.53 GB） | 32B（14.61 GB） | **16 GB 显存以上** |

轻量版用的时候，画布里要把「出片模型档位」选成「显存不够时用（W4A8）」——
**显存低于 12 GB 的话画布会自动帮你切，不用手动点**；同时「用首帧出片」会被禁用（见 6.4 末尾的说明）。

### 6.2 怎么装

1. 解压到任意位置（路径别带特殊符号，空格可以）。
2. **双击 `一键部署.bat`**。
3. 弹窗里选 **ComfyUI 根目录** —— 就是里面直接有 `models` 和 `custom_nodes` 两个文件夹的那一层。
   （如果你用的是整合包，通常路径像 `...\ComfyUI-aki\ComfyUI-aki-v3\ComfyUI`；
   选到 `ComfyUI-aki-v3` 这一层它会提示「不像 ComfyUI」。）
4. 确认复制；最后问「装 N 个节点包的 pip 依赖」时选 **Y**。
5. **重启一次 ComfyUI**，节点才会加载。

它自己干这几件事：

- 把包里的 `models\` 和 `custom_nodes\` 按原结构复制到 ComfyUI；
- 会读 `extra_model_paths.yaml`：如果模型挂在别的盘，它认得出来，不会误判成缺文件再复制一份；
- 用 **ComfyUI 自带的 Python** 装节点依赖：先预演一遍，缺什么装什么，已经满足的直接跳过；
- 不会去碰 ComfyUI 其它文件。

### 6.3 包里都有什么，哪些其实可以不装

**节点包**：

| 包 | 用途 | 必需吗 |
|---|---|---|
| `ComfyUI-Spectrum-MiniMax-H3` | H3 出片的核心节点，**没有它出不了片** | **必需** |
| `ComfyUI-H3-Latent-Relay` | 续镜衔接、多段拼接 | 强烈建议 |
| `comfyui-kjnodes` | SageAttention 加速 | 建议 |
| `ComfyUI-RMBG` | 场景「把参考图里的人去掉」 | 可选 |
| `comfyui-frame-interpolation` | 补帧 | 可选 |
| `ComfyUI-ClipProj` | **只有轻量包带**，低显存档的 4B 编码器必须配它 | 轻量版必需 |

**模型**：

| 文件 | 大小 | 用途 | 必需吗 |
|---|---|---|---|
| `krea2_turbo_fp8_scaled.safetensors` | 12.24 GB | 出图：首帧 / 角色设定图 / 场景空镜 / 四视角 | **必需** |
| `qwen3vl_4b_fp8_scaled.safetensors` | 4.88 GB | 上面那条出图链的文本编码器 | **必需** |
| `qwen_image_vae.safetensors` | 0.24 GB | 出图链的 VAE | **必需** |
| ref2va 主模型（高配 int8 / 轻量 W4A8） | 19.53 / 11.68 GB | 出片主模型：**用参考图出视频** | **必需** |
| `qwen3vl_32b_…`（高配）/ `qwen3vl_4b_int8_convrot` + `ClipProj`（轻量） | 14.61 / 5.01 GB | 出片链的文本编码器 | **必需** |
| `minimax_h3_video_vae_int8_convrot.safetensors` | 2.62 GB | 出片：视频 VAE | **必需** |
| `minimax_h3_audio_vae_fp32.safetensors` | 0.56 GB | 出片：音频 VAE | **必需** |
| `minimax_h3_ref2v_turbo_8step…`（仅高配） | 1.82 GB | 参考图出片的加速 LoRA（8 步） | 高配必需 |
| `krea2_identity_edit_v2.safetensors` | 1.70 GB | 首帧「锁住这个人」 | **必需** |
| `krea2_style_reference.safetensors` | 0.43 GB | 角色设定图「换视角」按钮 | 可选 |
| `QuadView_krea2_v1.safetensors` | 0.85 GB | 「生成四视角图」按钮 | 可选 |
| `minimax_h3_fl2va_pruned_int8_convrot.safetensors` | 19.53 GB | **只在「用首帧出片」这条路线用** | 看情况 |
| `minimax_h3_fl2v_turbo_8step…` | 1.82 GB | 同上，首帧出片的加速 LoRA | 看情况 |
| `qwen_image_edit_2511_fp8mixed.safetensors` | 19.12 GB | **场景多视角**、生成组（表情 / 服装 / 道具）、场景去人 | 可选（要这几个才装） |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | 8.74 GB | 上面那条改图链的文本编码器 | 可选（同上） |
| `qwen-image-edit-2511-multiple-angles-lora.safetensors` | 0.28 GB | 场景换机位靠它 | 可选（同上） |
| `Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors` | 0.79 GB | 上面那条链的 4 步加速，必须和多角度 LoRA 一起挂 | 可选（同上） |

### 6.4 只用「参考图出片」的话，可以省 21.4 GB

画布主路线是 **用参考图出片**，一次装好就能用。
**「用首帧出片」是另一条路**，它只多用到上表最后那两个文件。

不用这条路的话，解压后先把这两个删掉再跑 `一键部署.bat`（它只复制还在的文件）：

```
models\diffusion_models\minimax_h3_fl2va_pruned_int8_convrot.safetensors     19.53 GB
models\loras\minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors        1.82 GB
```

同理，不要「去人」「补帧」的，可以把 `custom_nodes\ComfyUI-RMBG\` 和
`custom_nodes\comfyui-frame-interpolation\` 两个目录删掉再部署。

> `fl2va` 没有低显存档：显存不到 12 GB 时画布会禁用「用首帧出片」，装了大模型也跑不动，轻量包用户可以一起删。

### 6.5 Qwen-Image-Edit 2511：场景多视角 / 生成组 / 场景去人（组件包里已带）

这四个文件（加共用 VAE 一共约 **29 GB**）现在**就在组件包里**，`一键部署.bat` 会一起装：

| 文件 | 大小 | 放到 | 干什么用 |
|---|---|---|---|
| `qwen_image_edit_2511_fp8mixed.safetensors` | 19.12 GB | `models\diffusion_models\` | 改图主模型 |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | 8.74 GB | `models\text_encoders\` | 改图链的文本编码器 |
| `Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors` | 0.79 GB | `models\loras\` | 4 步加速，必须和多角度 LoRA 一起挂 |
| `qwen-image-edit-2511-multiple-angles-lora.safetensors` | 0.28 GB | `models\loras\` | 场景换机位 |

`qwen_image_vae.safetensors` 两条链共用，包里本来就有。

用到它们的是三处：**场景「生成多视角」**、角色「生成组（表情 / 服装 / 道具）」、「把主参考里的人去掉」。
缺了不影响主流程：体检里「场景多视角」那一条会写出缺哪个文件，面板上对应的按钮变灰并注明缺的文件名。

**嫌大可以删**：不用这三个功能的话，把上面四个文件从包里删掉再部署，能省 29 GB。
用的是**旧版组件包**（没有这四个文件的），可以自己下：

| 文件 | 下载 |
|---|---|
| `qwen_image_edit_2511_fp8mixed.safetensors` | [HF](https://huggingface.co/Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors) · [镜像](https://hf-mirror.com/Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors) |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | [HF](https://huggingface.co/Comfy-Org/HunyuanVideo_1.5_repackaged/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors) · [镜像](https://hf-mirror.com/Comfy-Org/HunyuanVideo_1.5_repackaged/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors) |
| `Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors` | [HF](https://huggingface.co/lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors) · [镜像](https://hf-mirror.com/lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors) |
| `qwen-image-edit-2511-multiple-angles-lora.safetensors` | [HF](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA/resolve/main/qwen-image-edit-2511-multiple-angles-lora.safetensors) · [镜像](https://hf-mirror.com/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA/resolve/main/qwen-image-edit-2511-multiple-angles-lora.safetensors) |

### 6.6 SageAttention（可选，出片快约 55%）

出片默认开 SageAttention 加速，需要 **ComfyUI 的 Python** 里有 `sageattention` 包。
它**不是**节点包，`git clone` 装不上——是 pip 包，要按 ComfyUI 那套 torch / CUDA 版本装。

- **最省事**：画布里「设置 → 体检」，这一项红了就点旁边的「安装 / 重装」——它用 ComfyUI 自己的 pip 装
  （装不上会自动 `--force-reinstall`；缺 `triton` 时自动改装 `triton-windows`），装完自动复查。
- **手动**（体检里会显示 ComfyUI 用的那个解释器路径）：

```bat
"<ComfyUI 的 python.exe>" -m pip install sageattention
"<ComfyUI 的 python.exe>" -m pip install triton-windows
```

版本对不上（编译报错）时别硬装：画布会自动摘掉加速节点，照样能出片，只是慢一倍；
也可以在右侧面板把「SageAttention 加速」设成「关」。

### 6.7 RMBG 的模型（用「去人」才需要）

第一次用「去人」时它会自动下载 `BiRefNet-portrait`（约 844 MB）到 `ComfyUI\models\RMBG\BiRefNet\`。
国内网络下不动就手动下：
<https://huggingface.co/1038lab/BiRefNet/resolve/main/BiRefNet-portrait.safetensors>
（镜像：<https://hf-mirror.com/1038lab/BiRefNet/resolve/main/BiRefNet-portrait.safetensors>）
连同同仓库的 `birefnet.py`、`BiRefNet_config.py`、`config.json` 一起放进那个目录。

### 6.8 模型想放别的盘

ComfyUI 支持 `extra_model_paths.yaml`：把模型放任意位置，再让 ComfyUI 挂进来。

在 `ComfyUI\extra_model_paths.yaml` 里写：

```yaml
comfyui:
    base_path: <你的模型存放根目录>
    diffusion_models: |
         <你的模型存放根目录>/diffusion_models
    text_encoders: |
         <你的模型存放根目录>/text_encoders
    loras: |
         <你的模型存放根目录>/loras
    vae: |
         <你的模型存放根目录>/vae
```

> 这份文件不需要手写完整版：ComfyUI 装的目录里通常有个 `extra_model_paths.yaml.example`，复制改名再改路径即可。改完重启 ComfyUI。
> 组件包的部署脚本会读这个文件，模型已经在别的盘就不会重复复制。

---

## 8. 第 7 步：启动

顺序很重要：**先 ComfyUI，后画布**。

1. 启动 ComfyUI，确认 `http://127.0.0.1:8188` 能打开。
2. 双击 **`启动画布.bat`**。
   不会有黑窗口弹出来，服务在后台起，几秒后浏览器自己打开画布。
3. 浏览器没自动开就手动访问 `http://127.0.0.1:8766/`。

**关闭**：双击 `关闭画布.bat`（只杀 8766 上的 python，不碰 ComfyUI）。

**常用参数**：

```bat
:: 换端口（8766 被占了）
启动画布.bat --port 8770

:: 或者设环境变量
set CANVAS_PORT=8770
启动画布.bat
```

**启动不弹窗，那出错了怎么知道？** 真出问题时系统会弹一个对话框告诉你，
详细过程写在下面前两个日志文件里。

**日志位置**：

```
out\canvas_launch.log   ← 启动器每一步
out\canvas.log          ← 画布后端日志（报错都在这）
```

---

## 9. 第 8 步：画布设置页（右上角「设置」）

首次打开先做一次配置：

1. **ComfyUI 文件夹**：点「浏览…」选你 ComfyUI 的根目录（有 `main.py` / `models\` / `input\` 那一层）。
   选错层级不用慌——选成外壳目录、选进 `models\` 里，它都会自动纠正并告诉你纠到了哪。
2. **点「体检」**：逐项检查
   - 目录、服务（8188 在不在）、子目录（models / input / output）
   - **权重**：逐个查，缺的会直接列出 **HF 下载链接**、**hf-mirror 镜像**、**该放哪个目录**
   - **节点**：5 个包逐个查，缺的会给出 **`git clone` 地址**
   - 出片用的 H3 权重（ref2va / fl2va / turbo LoRA）单独列，缺了同样给链接

体检全绿 = 可以出片。

### 画风怎么选（全片 / 单个素材）

- **新建素材弹窗里的「画风」**：建角色 / 场景 / 道具时选，只影响这一次生成。新集默认 `CG 人物 + 实拍背景`（cgphoto）。
- **右侧镜头面板的「画风」**：这一镜用什么画风，留空就跟随项目的默认。
- 想「真人」选 `写实照片`，想动画选 `动画 · 赛璐璐`——画风词放在提示词最前面，Krea2 才会按这个介质出图。

---

## 9.1 升级到新版本

画布加载时问一次 GitHub，仓库有新提交就在页面顶部提示一行「有新版本可用：本机 xxx → 仓库 yyy」，
点 × 之后同一版本不再提示。连不上 GitHub 时不提示，也不影响使用。

更新方式按你当初怎么装的来：

| 装法 | 怎么升级 |
| --- | --- |
| `git clone` 装的（GitHub 或 Gitee 都行） | 进仓库目录执行 `git pull`，然后双击 `重启画布.bat` |
| 下载 ZIP 装的 | 重新下载 ZIP、解压覆盖到原目录。**`projects\`、`素材\`、`out\` 是你的数据和片子，别删** |

`projects`、`素材`、`out` 都在 `.gitignore` 里，`git pull` 不会动它们，也不会冲突。

---

## 10. 常见问题

**Q1：双击只闪一下，或者窗口里一大串 traceback 说 `No module named 'fastapi'`**
→ 依赖没装，或装到了另一个 Python 上。**最省事：双击 `安装依赖.bat`**，它自己找解释器、自己装。
新版启动器也会直接在窗口里说：`缺 Python 依赖：fastapi, ...`，并提示去双击 `安装依赖.bat`，
同时给出该用哪个解释器执行 pip。

**Q2：体检说缺节点，但看着都装了**
- 装完节点**必须重启 ComfyUI**。
- 报「ComfyUI 官方」的那几个（`MiniMaxH3ReferenceToVideo` 等）不是节点包，是 **ComfyUI 版本太老**，升级 ComfyUI 即可。
- 装 ZIP 的注意别套两层目录。

**Q3：体检说缺权重**
→ 照体检里给的链接下，放进它写的那一行目录（`ComfyUI\models\<子目录>\`）。下完再点一次体检。

**Q4：浏览器打不开 / 提示无法连接**
- 看 `out\canvas.log` 最后几行。
- 或者端口被别的程序占了：`netstat -ano | findstr :8766`，改用 `--port 8770`。

**Q5：模型放 D 盘，体检说找不到**
→ 第 6.8 节，用 `extra_model_paths.yaml` 挂进来；或者把模型挪回 `ComfyUI\models\` 对应子目录。

**Q6：改了 `canvas\server.py` 不生效**
→ 画布要**关掉再启动**：`关闭画布.bat` → `启动画布.bat`。
启动器发现端口已经开着时只会开浏览器、不会重启服务，所以光双击不会加载新代码。

**Q7：出片报 OOM / 特别慢**
- 显存不够：H3 主模型 19.5 GB + 文本编码器 14.6 GB，建议 24 GB 显存。
- 确认 turbo LoRA 挂上了（8 步档），并且步数没被设得过高。
- 关掉别的占显存的程序。

**Q8：ComfyUI 里报缺 `PathchSageAttentionKJ` 但不影响出片**
→ 那是 kjnodes 的 SageAttention 加速节点，缺了会自动退回 SDPA，慢一些。想快就装第 6 步组件包里的 `comfyui-kjnodes`。

---

## 11. 显存不够（OOM）怎么办

**症状**：点「出视频」后失败，报 `CUDA out of memory` / `torch.cuda.OutOfMemoryError`，
或者 ComfyUI 控制台红字刷一片 `Allocation on device` 之类。画布这边会直接弹出「显存不够」并附下面这套建议。

**为什么会 OOM**：H3 出片要同时装两块大权重——主模型约 **19.5 GB**、文本编码器约 **14.6 GB**。
8 GB 显卡物理上塞不下，ComfyUI 只能把权重在「显存 ↔ 内存 ↔ 磁盘」之间来回换；换不过来就 OOM。

按这个顺序试：

1. **给 ComfyUI 加 `--lowvram`**（最有效）。
   整合包/便携包一般改 `run_nvidia_gpu.bat` 里那行，或在命令行里：
   ```bat
   "<ComfyUI 的 python.exe>" -s main.py --lowvram --auto-launch
   ```
   更极端的显存（≤6 GB）可以试 `--novram`，速度会更慢。
2. **把这一镜缩短**（比如 3 秒）。帧数要满足 `17k+5`，越短越省。
3. **关掉其它吃显存的程序**（浏览器视频标签、别的 AI 工具）。
4. **切到 8 GB 低配档**：右侧「出片模型档位」选「低显存（W4A8 + 4B 编码器）」，配置见下面 11.0。
5. **物理升级到 16–24 GB 显卡**。

**预期**：8 GB 显存不是不能跑，是「能跑但很慢」，一条 5 秒片可能要十几分钟到半小时以上。
画布「体检」里会显示显存总量与空闲量；低于 12 GB 会标黄并给出这条建议，出片报 OOM 时也会直接告诉你按上面哪几步做。

### 11.0 8 GB 显存能不能跑

能，但两头都要缩小，再配 `--lowvram`：

| 角色 | 标准档 | 8 GB 方案 |
|---|---|---|
| 主模型 | `minimax_h3_ref2va_pruned_int8_convrot` 19.5 GB | **`minimax_h3_ref2va_pruned_w4a8_mixed` 11.7 GiB**（[starsfriday/MiniMax-H3-w4a8](https://huggingface.co/starsfriday/MiniMax-H3-w4a8)） |
| 文本编码器 | `qwen3vl_32b_minimax_h3_nvfp4_awq` 14.6 GB | **`qwen3vl_4b_int8_convrot` ~4.9 GB** + ClipProj 矩阵（[ClipProj-MiniMax-H3](https://huggingface.co/NicoLab28/ClipProj-MiniMax-H3)） |
| 启动参数 | 默认 | `--lowvram --fp16-vae`（**不要**加 `--cpu-vae`） |
| 出片参数 | 8 步（画布默认） | 480×864、158 帧、euler + simple |
| 额外节点 | — | [ComfyUI-ClipProj](https://github.com/nicolab28/ComfyUI-ClipProj)（≥0.1.13，提供 `ClipProjApply`） |

参考环境：RTX 4060 Laptop 8 GB 显存 + 16 GB 内存，来源
[reventadirecta/MiniMax-H3-ComfyUI-8GB-VRAM](https://github.com/reventadirecta/MiniMax-H3-ComfyUI-8GB-VRAM)（MIT）。

用画布「低显存（W4A8 + 4B 编码器）」档加 `--lowvram --fp16-vae`，8 GB 显存 + 32 GB 内存的机器上
608×352、5 秒片约 7 分钟（20 步；现在默认 8 步会更快）。

画布「体检 → 8 GB 显存方案」那一段会把这四个文件的下载链接、存放目录、启动参数、推荐分辨率都列出来；
缺哪个标哪个。装好 `ComfyUI-ClipProj` 节点、三个文件到位后，**在右侧「出片模型档位」选「低显存（W4A8 + 4B 编码器）」**
即可——画布会自动换主模型、换 4B 编码器（type=krea2）、插入 `ClipProjApply` 投影，并把尺寸切到 608×352（横）/ 480×864（竖）。

另外一条老路：`--lowvram` 直接跑标准档（慢，且必须有足够内存）。

## 12. 目录结构（运行后）

```
GuoBaoCanvas\
├── 启动画布.bat / 关闭画布.bat
├── requirements.txt
├── settings.json          ← 首次保存设置后生成（含 API key，别外传，已在 .gitignore）
├── canvas\server.py       ← 画布后端
├── canvas\web\            ← 前端（app.js / index.html / style.css）
├── core\                  ← 构图 / 提示词 / 存储 / 媒体工具
├── steps\                 ← 出片步骤
├── engines\ styles\   ← 引擎参数 / 画风
├── tools\                 ← launch_canvas / stop_canvas / pick_dir
├── projects\              ← 你的集（数据，不进 git）
├── 素材\                  ← 角色 / 场景 / 道具的图，按集分类
└── out\                   ← 日志、单片、成片
```

---

## 13. 已知限制

- 只有 Windows 启动脚本；其它系统需要自己 `python canvas/server.py --port 8766`。
- 画布主路线是 **ref2va（参考图生成）**；`fl2va` 图生视频要额外 2 个权重（见 6.3 表里标「看情况」的两行）。
- 出片是 ComfyUI 在跑：关画布不会中断已提交的任务，要停得去 ComfyUI 里取消。
- 模型文件名要和默认一致；组件包里的名字是对的，别自己改。

---

## 附：参考环境

| 项 | 值 |
|---|---|
| 显卡 | NVIDIA GeForce RTX 5090 Laptop，24 GB |
| 驱动 | 621.01 |
| Python | 3.13.11 |
| torch | 2.9.1+cu130（ComfyUI 那边） |
| ComfyUI | 0.42.1 |
| 画布端口 | 8766 |
 


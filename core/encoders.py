"""H3 文本编码器：NVFP4 只有 Blackwell（50 系）才有原生支持。

40 系（以及更老的卡）拿 nvfp4_awq 那份编码器跑，提示词等于没读进去：
实测表现为画面内容和提示词完全无关、一条 5 秒片里切出十几个镜头。
同一模型的 int8_convrot 量化版在安培/艾达卡上都正常。

三档选择，优先级：镜头 video.text_encoder > 项目 video_text_encoder > 自动。
自动档按 ComfyUI 报的设备名判断：**只有 50 系（Blackwell）用 nvfp4，其余一律 int8**。
认不出设备名时也走 int8 —— int8 在任何卡上都能跑，猜错的代价只是慢一点；
反过来猜成 nvfp4，40 系会静默出废片。
落地前会核对 ComfyUI 的实际清单（object_info）：选的那份没装就退到已装的
另一份并打印一行，两份都没装才返回空串——调用方保持模板默认，让 ComfyUI 自己报错。
"""
from __future__ import annotations

import re

from . import comfy, settings

AUTO = "auto"
NVFP4 = "nvfp4"
INT8 = "int8"
CHOICES = (AUTO, INT8, NVFP4)

# 档位 → settings 里的权重键
_KEY = {NVFP4: "h3_clip", INT8: "h3_clip_int8"}

_device_cache: str | None = None


def device_name(force: bool = False) -> str:
    """ComfyUI 报的第一块显卡名（例如 NVIDIA GeForce RTX 4070 Ti）；查不到返回空串。"""
    global _device_cache
    if _device_cache is not None and not force:
        return _device_cache
    name = ""
    try:
        s = comfy.stats()
        name = str(((s.get("devices") or [{}])[0] or {}).get("name") or "")
    except Exception:      # noqa: BLE001 - 离线时不该耽误出片，按未知处理（走 nvfp4）
        name = ""
    _device_cache = name
    return name


def series(name: str = "") -> str:
    """从设备名里取到代数：'RTX 4070 Ti' → '40'，'RTX 5090' → '50'；认不出返回空串。"""
    m = re.search(r"RTX\s*(\d{2})\d{2}", name or "", re.I)
    return m.group(1) if m else ""


def auto_choice() -> str:
    """自动档：只有 50 系（Blackwell）有 NVFP4 硬件，用 nvfp4；其余全走 int8。

    认不出设备名（ComfyUI 没开、名字不带 RTX）也返回 int8：
    int8 慢一点但哪块卡都能跑，猜成 nvfp4 在 40 系上是静默出废片。
    """
    return NVFP4 if series(device_name()) == "50" else INT8


def _file(choice: str) -> str:
    return settings.model(_KEY.get(choice, "h3_clip"))


def installed() -> set[str]:
    """ComfyUI 清单里实际存在的编码器文件名。查不到返回空集（退化成不校验）。"""
    try:
        req = comfy.object_info("CLIPLoader")["CLIPLoader"]["input"]["required"]
        return set(req["clip_name"][0] or [])
    except Exception:      # noqa: BLE001
        return set()


def resolve(choice: str = "") -> tuple[str, str]:
    """返回 (实际用的档位, 文件名)。

    降级规则看**显卡能不能读**，不是看意图：
      · 要 nvfp4 没装 → 退 int8（int8 哪块卡都能跑，安全）
      · 要 int8 没装、卡是 50 系 → 退 nvfp4（50 系读 nvfp4 也是对的，等价）
      · 要 int8 没装、卡不是 50 系 → 报错。拿 nvfp4 顶上就是静默出废片，
        宁可拦住让人去装，也不能偷偷降级。
    """
    want = str(choice or "").strip().lower()
    explicit = want in (NVFP4, INT8)
    if want not in (NVFP4, INT8):
        want = auto_choice()
    _s = series(device_name())
    # 手动选了 NVFP4 但卡不是 50 系：不拦（用户可能就想对比），但必须出声
    if explicit and want == NVFP4 and _s not in ("50", ""):
        print(f"  ! 显卡是 RTX {_s} 系，NVFP4 只有 50 系能正确解码："
              f"这条片子很可能和提示词对不上，建议换回 int8")
    have = installed()
    first = _file(want)
    if not have or first in have:
        return want, first
    other = INT8 if want == NVFP4 else NVFP4
    alt = _file(other)
    if want == NVFP4 and alt in have:
        print(f"  ! 文本编码器 {first} 不在 ComfyUI 清单里，改用 {alt}（int8 哪块卡都能跑）")
        return other, alt
    if want == INT8 and alt in have:
        if _s == "50":
            print(f"  ! 文本编码器 {first} 不在 ComfyUI 清单里，改用 {alt}"
                  f"（50 系读 NVFP4 也是对的，效果等价）")
            return other, alt
        why = ("你选了 int8 版" if explicit else "这块显卡需要 int8 版")
        raise RuntimeError(
            f"{why}的 H3 文本编码器，但 ComfyUI 的 models\\text_encoders 里只有 {alt}"
            f"（NVFP4 只有 50 系能正确解码，40 系及更老用它画面会和提示词完全无关）。"
            f"请把 {first} 放进 ComfyUI\\models\\text_encoders"
            f"（必备组件包里有这份），或跑一次「必备组件」的一键部署")
    print(f"  ! 文本编码器 {first} / {alt} 都没装，保持模板默认")
    return want, ""


def for_shot(shot: dict, proj: dict) -> str:
    """这一镜该用哪个编码器文件名（交给 graphs 覆盖 CLIPLoader）。"""
    v = (shot or {}).get("video") or {}
    choice = str(v.get("text_encoder") or (proj or {}).get("video_text_encoder") or "")
    return resolve(choice)[1]


def report() -> dict:
    """给画布界面：检测到的卡、自动档落在哪一档、两份文件装没装。"""
    have = installed()
    dev = device_name()
    auto = auto_choice()
    files = {}
    for k in (NVFP4, INT8):
        fn = _file(k)
        files[k] = {"file": fn, "ok": (not have) or fn in have}
    return {"device": dev, "series": series(dev), "auto": auto, "files": files}

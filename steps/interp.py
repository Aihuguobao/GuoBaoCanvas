"""Interpolate a shot's master to 48fps and store it as the new master.

The output name carries the seed and a timestamp: a fixed name meant every
re-generation of the same shot overwrote the previous interpolated file,
which broke playback for whoever had it open.
"""
from __future__ import annotations

import os
import time

from core import media, store

AGENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _unique(path: str) -> str:
    """Never overwrite an existing file; add -2, -3 ... instead."""
    if not os.path.exists(path):
        return path
    stem, ext = os.path.splitext(path)
    for i in range(2, 100):
        cand = f"{stem}-{i}{ext}"
        if not os.path.exists(cand):
            return cand
    raise ValueError(f"too many files with the same name: {os.path.basename(path)}")


def run(ep: str, sid: str, src: str = "") -> dict:
    shot = store.shot(ep, sid)
    st = shot.get("state") or {}
    src = src or st.get("chosen_video") or st.get("video") or ""
    if not src or not os.path.isfile(src):
        raise ValueError("这一镜还没有成片，先出视频再补帧")
    chk = media.probe(src)
    if "48" in str(chk.get("fps") or ""):
        raise ValueError("这条母版已经是 48fps 了")

    runs = list(st.get("video_runs") or [])
    src_run = next((r for r in runs if r.get("path") == src), {})
    seed = src_run.get("seed") or st.get("video_seed") or 0
    try:
        seed = int(seed)
    except (TypeError, ValueError):
        seed = 0
    stamp = time.strftime("%Y%m%d_%H%M%S")

    out_dir = os.path.join(AGENT, "out", "单片", store.slug(ep))
    os.makedirs(out_dir, exist_ok=True)
    out = _unique(os.path.join(out_dir, f"{sid}_s{seed}_{stamp}_48fps.mp4"))
    part = out + ".part.mp4"

    t0 = time.time()
    try:
        media.interpolate(src, part)
        info = media.probe(part)
        duration = float(info.get("duration") or 0)
        if duration <= 0 or "48" not in str(info.get("fps") or ""):
            raise ValueError(f"bad interpolation result: {info.get('duration')}s {info.get('fps')}")
        # write under a temporary name, then rename: readers never see a half-written file
        os.replace(part, out)
    except Exception:
        if os.path.isfile(part):
            try:
                os.remove(part)
            except OSError:
                pass
        raise
    took = round(time.time() - t0, 1)
    info = media.probe(out)

    poster = ""
    try:
        poster = media.poster(
            out, _unique(os.path.join(AGENT, "projects", store.slug(ep), "assets",
                                      f"{sid}_poster_{stamp}_48fps.png")))
    except Exception as exc:  # noqa: BLE001 - a missing poster must not block interpolation
        print(f"  ! 补帧版抽封面失败：{exc}")
    runs = [r for r in runs if r.get("path") != out]
    runs.append({"path": out, "seed": seed,
                 "prompt": src_run.get("prompt") or "", "poster": poster,
                 "interpolated_from": src,
                 "at": time.strftime("%Y-%m-%d %H:%M:%S")})
    store.set_state(ep, sid, video_runs=runs, video=out, chosen_video=out,
                    interpolated_from=src)
    mb = round(os.path.getsize(out) / 2**20, 2)
    print(f"  补帧 {ep}/{sid}：{os.path.basename(src)} → {os.path.basename(out)} "
          f"{info.get('duration')}s {info.get('fps')} 用了 {took}s")
    return {"ok": True, "path": out, "seconds": info.get("duration"),
            "fps": info.get("fps"), "took": took, "mb": mb}

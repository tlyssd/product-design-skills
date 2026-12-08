#!/usr/bin/env python3
"""把 HTML 设计稿渲染成 PNG 截图。

用法:
    python3 shot.py <input.html> [output.png] [--width 1420] [--height 1180] [--scale 2]

行为:
  - 自动寻找本机 Chrome / Chromium / Edge
  - 用 --headless=new 渲染，带虚拟时间预算等 JS 跑完
  - 输出默认与输入同名 .png

依赖: 无（只用标准库 + 本机浏览器）。这是刻意的——不引入 playwright
可以让脚本在任何装了 Chrome 的机器上直接跑通。
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/snap/bin/chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_chrome() -> str:
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    # 最后尝试 PATH
    for name in ("google-chrome", "chromium", "chrome", "msedge"):
        from shutil import which

        p = which(name)
        if p:
            return p
    raise SystemExit(
        "找不到 Chrome/Chromium。安装 Chrome 或设置环境变量 CHROME_PATH 指向可执行文件。"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="HTML 设计稿转 PNG 截图")
    ap.add_argument("html", help="输入 HTML 文件路径")
    ap.add_argument("out", nargs="?", help="输出 PNG 路径（默认同名 .png）")
    ap.add_argument("--width", type=int, default=1420, help="视口宽度，默认 1420")
    ap.add_argument("--height", type=int, default=1180, help="视口高度，默认 1180")
    ap.add_argument("--scale", type=float, default=2.0, help="像素密度，默认 2（高清）")
    ap.add_argument("--wait", type=int, default=2500, help="虚拟时间预算 ms，默认 2500")
    args = ap.parse_args()

    src = Path(args.html).expanduser().resolve()
    if not src.exists():
        raise SystemExit(f"输入文件不存在: {src}")

    out = Path(args.out).expanduser().resolve() if args.out else src.with_suffix(".png")
    out.parent.mkdir(parents=True, exist_ok=True)

    chrome = find_chrome()
    # 独立 user-data-dir，避免与用户正在用的 Chrome 抢锁
    profile = tempfile.mkdtemp(prefix="shot-chrome-")

    # 某些受限环境（容器、企业策略、部分 CI）里 Chrome 无法初始化自己的沙箱，
    # 会大量报 "sandbox initialization failed: Operation not permitted"。
    # 通过环境变量 SHOT_NO_SANDBOX=1 可关闭，默认不关（保持安全性）。
    extra = []
    if os.environ.get("SHOT_NO_SANDBOX") == "1":
        extra.append("--no-sandbox")

    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        *extra,
        f"--user-data-dir={profile}",
        f"--force-device-scale-factor={args.scale}",
        f"--window-size={args.width},{args.height}",
        f"--screenshot={out}",
        f"--virtual-time-budget={args.wait}",
        src.as_uri(),
    ]

    proc = subprocess.run(cmd, capture_output=True, text=True)

    # 判断成功只看文件是否产出（Chrome 常返回非 0 但截图成功）
    if not out.exists() or out.stat().st_size == 0:
        combined = proc.stdout + proc.stderr
        sys.stderr.write(combined[-2000:] + "\n")
        if "sandbox initialization failed" in combined or "Operation not permitted" in combined:
            sys.stderr.write(
                "\n本机 Chrome 无法初始化沙箱（常见于容器/受限环境）。\n"
                "解决办法：加环境变量重试 ——\n"
                "    SHOT_NO_SANDBOX=1 python3 scripts/build_mock.py spec.json -o design.html --then-shot\n"
            )
        elif "already running" in combined or "SingletonLock" in combined:
            sys.stderr.write(
                "\nChrome 配置文件被占用。脚本每次会用独立临时目录，若仍失败请关闭 Chrome 后重试。\n"
            )
        raise SystemExit(f"截图失败，未生成 {out}")

    w, h = _png_size(out)
    print(f"ok  {out}")
    print(f"    {out.stat().st_size // 1024} KB  {w}x{h}  @{args.scale}x")
    return 0


def _png_size(path: Path):
    """从 PNG 头部读取真实像素尺寸，用于确认输出没有裁切。"""
    with path.open("rb") as f:
        head = f.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return ("?", "?")
    w = int.from_bytes(head[16:20], "big")
    h = int.from_bytes(head[20:24], "big")
    return (w, h)


if __name__ == "__main__":
    sys.exit(main())

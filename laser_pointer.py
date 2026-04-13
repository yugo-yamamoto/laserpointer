#!/usr/bin/env python3
"""
Laser Pointer Overlay for Windows
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
標準ライブラリのみ使用（追加インストール不要）
  tkinter  — ウィンドウ作成・描画
  ctypes   — Win32 API 直接呼び出し

Usage:
    python laser_pointer.py   (Ctrl+C to quit)
"""

import sys
import time
import signal
import ctypes
import ctypes.wintypes
from collections import deque
import tkinter as tk

# ── Win32 定数 ────────────────────────────────────────────────────────────────
GWL_EXSTYLE       = -20
WS_EX_LAYERED     = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW  = 0x00000080
WS_EX_APPWINDOW   = 0x00040000
GA_ROOT           = 2

SM_XVIRTUALSCREEN  = 76
SM_YVIRTUALSCREEN  = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

user32 = ctypes.windll.user32

# ── 設定 ──────────────────────────────────────────────────────────────────────
BG_COLOR    = "#010101"   # チョーマキー色 — Win32 がこの色を透明にする

MAIN_RADIUS = 10    # グロー外径 (px)
CORE_RADIUS = 2     # 中心白点の半径 (px)
GLOW_LAYERS = 10    # 放射グラデーションの分解能

TRAIL_LIFE  = 1.5   # トレイルが残る時間 (秒)
TRAIL_CAP   = 800   # トレイルの最大保持点数

FPS      = 60
FRAME_MS = 1000 // FPS
# ─────────────────────────────────────────────────────────────────────────────


def lerp_color(a: tuple, b: tuple, t: float) -> tuple:
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def safe_color(c) -> tuple:
    """各チャンネルをチョーマキー値に一致しないよう保護する。"""
    return tuple(max(v, 2) for v in c)


def to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def get_virtual_screen() -> tuple:
    vx = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    vy = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    vw = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    vh = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    return vx, vy, vw, vh


def setup_overlay(hwnd: int) -> None:
    """
    WS_EX_TRANSPARENT  — マウス/キー入力をすべて下のウィンドウへ透過
    WS_EX_TOOLWINDOW   — タスクバー・Alt+Tab から非表示
    WS_EX_LAYERED は tkinter の -transparentcolor が設定済みなので OR で保持する
    """
    ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    ex |= WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
    ex &= ~WS_EX_APPWINDOW
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex)


def main() -> None:
    vx, vy, vw, vh = get_virtual_screen()

    root = tk.Tk()
    root.overrideredirect(True)                        # タイトルバー・枠を除去
    root.geometry(f"{vw}x{vh}+{vx}+{vy}")            # 全モニターをカバー
    root.wm_attributes('-topmost', True)               # 常に最前面
    root.wm_attributes('-transparentcolor', BG_COLOR)  # WS_EX_LAYERED + チョーマキー

    canvas = tk.Canvas(root, bg=BG_COLOR, highlightthickness=0)
    canvas.pack(fill=tk.BOTH, expand=True)

    root.update()  # HWND が確定するまで描画を進める

    # ウィンドウが実体化してから WS_EX_TRANSPARENT を追加する
    # GetAncestor(GA_ROOT) でトップレベルの HWND を確実に取得する
    hwnd = user32.GetAncestor(root.winfo_id(), GA_ROOT)
    setup_overlay(hwnd)

    trail: deque = deque(maxlen=TRAIL_CAP)

    def frame() -> None:
        now = time.monotonic()

        pt = ctypes.wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        lx, ly = pt.x - vx, pt.y - vy

        trail.append((lx, ly, now))

        cutoff = now - TRAIL_LIFE
        while trail and trail[0][2] < cutoff:
            trail.popleft()

        canvas.delete("all")

        # ── トレイル ──────────────────────────────────────────────────────
        for tx, ty, ts in trail:
            age  = now - ts
            fade = max(0.0, 1.0 - age / TRAIL_LIFE) ** 0.6
            if fade < 0.05:
                continue
            r = max(1, int(MAIN_RADIUS * 0.9 * fade))
            col = safe_color((
                min(255, int(255 * fade ** 0.4)),
                min(255, int(80  * fade)),
                min(255, int(20  * fade)),
            ))
            canvas.create_oval(tx - r, ty - r, tx + r, ty + r,
                               fill=to_hex(*col), outline="")

        # ── メイングロードット ────────────────────────────────────────────
        for i in range(GLOW_LAYERS, 0, -1):
            r   = max(1, int(MAIN_RADIUS * i / GLOW_LAYERS))
            col = safe_color(lerp_color((255, 255, 255), (200, 5, 5), i / GLOW_LAYERS))
            canvas.create_oval(lx - r, ly - r, lx + r, ly + r,
                               fill=to_hex(*col), outline="")

        # ── コア ──────────────────────────────────────────────────────────
        canvas.create_oval(
            lx - CORE_RADIUS, ly - CORE_RADIUS,
            lx + CORE_RADIUS, ly + CORE_RADIUS,
            fill="white", outline="",
        )

        root.after(FRAME_MS, frame)

    def on_ctrl_c(sig, frame_):
        root.destroy()
        sys.exit(0)

    signal.signal(signal.SIGINT, on_ctrl_c)

    print("Laser Pointer active — Ctrl+C to quit")

    root.after(0, frame)
    root.mainloop()


if __name__ == "__main__":
    main()

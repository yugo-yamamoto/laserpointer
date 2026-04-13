# Laser Pointer

マウスカーソルの位置にレーザーポインター風のグローエフェクトとモーショントレイルを表示する Windows 用オーバーレイツールです。

## 動作環境

- Windows 10 / 11
- Python 3.8 以上

## インストール

追加パッケージのインストールは不要です。`tkinter` と `ctypes` は Python 標準ライブラリに含まれています。

## 起動方法

```bash
python laser_pointer.py
```

または `laser_pointer.py` をダブルクリック（コンソールウィンドウが併表示されます）。

## 終了方法

起動したコンソールウィンドウで `Ctrl+C`

## 設定

`laser_pointer.py` 冒頭の定数を編集することで外観を調整できます。

| 定数 | デフォルト | 説明 |
|------|-----------|------|
| `MAIN_RADIUS` | `10` | グローの外径（px） |
| `CORE_RADIUS` | `2` | 中心白点の半径（px） |
| `GLOW_LAYERS` | `10` | グローのグラデーション分解能 |
| `TRAIL_LIFE` | `1.5` | トレイルが残る時間（秒） |
| `TRAIL_CAP` | `800` | トレイルの最大保持点数 |
| `FPS` | `60` | 描画フレームレート |

## 仕組み

| モジュール | 用途 |
|-----------|------|
| `tkinter` | ウィンドウ作成・Canvas 描画・イベントループ |
| `ctypes` | Win32 API 直接呼び出し |

| Win32 API | 役割 |
|-----------|------|
| `wm_attributes('-transparentcolor')` | `WS_EX_LAYERED` + チョーマキー透明化 |
| `WS_EX_TRANSPARENT` | クリック・キー入力を下のウィンドウへ透過 |
| `wm_attributes('-topmost')` | 常に最前面に表示 |
| `WS_EX_TOOLWINDOW` | タスクバー・Alt+Tab から非表示 |
| `SM_XVIRTUALSCREEN` / `SM_CXVIRTUALSCREEN` | マルチモニター全体をカバー |
| `GetCursorPos()` | 全モニター対応のカーソル座標取得 |
| `GetAncestor(GA_ROOT)` | トップレベル HWND の確実な取得 |

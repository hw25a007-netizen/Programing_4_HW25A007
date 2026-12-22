import subprocess
import mysql.connector
import time
import datetime
import sqlAction
import tkinter as tk
from PIL import Image, ImageTk,ImageSequence
import random
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "Image")
#Macへ通知を飛ばす

def resource_path(relative_path):
    """PyInstallerでバイナリ化した後のパスと通常の実行パスを両立する"""
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

def _esc(s):
    """AppleScript文字列リテラル用にエスケープ"""
    return str(s).replace("\\", "\\\\").replace('"', '\\"')

def play(title, message, subtitle="", sound="Default"):
    script = f'display notification "{_esc(message)}" with title "{_esc(title)}"'
    if subtitle:
        script += f' subtitle "{_esc(subtitle)}"'
    if sound:
        script += f' sound name "{_esc(sound)}"'
    subprocess.run(["osascript", "-e", script])

#ポップアップ通知
def popup(name,priority,remind):
    title = "リマインド"
    canselCount = 0
    for n in range(5):
        script = f'button returned of (display dialog "タスク : {name} のリマインド \n優先度 : {priority} "'
        script += 'buttons {"OK","NO"} default button 1 '
        script += f'with title "{title}"'

        script += ')'
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,  # 出力を文字列(str)として取得
            check=True  # osascript側でエラー（ダイアログをEscで閉じる等）が発生したら例外を出す
        )

        # 末尾の改行コードを削除してボタン名を取得
        selected_button = result.stdout.strip()
        print(f"選択されたボタン: {selected_button}")
        if(selected_button == "OK"):
            break
        else:
            canselCount += 1
            title = f"やれよ({canselCount})"
            play("やれ","やれ","やれ","Sosumi")

def ImagePopup():
    script = 'do shell script "qlmanage -p /Users/hw25a007/Pictures/eureka!.jpeg >& /dev/null &"'
    subprocess.run(["osascript", "-e", script])
    script = 'tell application "qlmanage" to activate'
    subprocess.run(["osascript", "-e", script])


def show_multiple_windows(image_paths):
    # 1. 親となるルートウィンドウを作り、本体自体は非表示にする
    root = tk.Tk()
    root.withdraw()

    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()

    # ガベージコレクション（画像消滅）を防ぐため参照を保持するリスト
    image_refs = []
    open_windows = []

    def close_window(win):
        win.destroy()
        open_windows.remove(win)
        # すべてのウィンドウが閉じられたらプログラムを終了する
        if not open_windows:
            root.destroy()

    for i, path in enumerate(image_paths):
        # 2. 2つ目以降は必ず Toplevel() を使う
        win = tk.Toplevel(root)
        win.title(f"Notice {i + 1}")
        win.configure(bg="black")

        # 最前面に固定
        win.attributes("-topmost", True)

        # 画面の8割程度のサイズにし、少しずつ右下にずらして重なりが分かるようにする
        win_w = int(screen_w * 0.8)
        win_h = int(screen_h * 0.8)
        offset = i * 40  # 40pxずつずらす
        win.geometry(f"{win_w}x{win_h}+{offset}+{offset}")

        # 画像の読み込みとリサイズ
        img = Image.open(path)
        ratio = min(win_w / img.width, win_h / img.height)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)

        tk_img = ImageTk.PhotoImage(img)
        image_refs.append(tk_img)  # 参照を保持（重要）

        label = tk.Label(win, image=tk_img, bg="black", borderwidth=0)
        label.pack(expand=True)

        # Escキーやクリックでそのウィンドウを閉じる
        win.bind("<Escape>", lambda e, w=win: close_window(w))
        # label.bind("<Button-1>", lambda e, w=win: close_window(w))
        # 右上の「×」ボタンで閉じたときの処理
        win.protocol("WM_DELETE_WINDOW", lambda w=win: close_window(w))

        open_windows.append(win)

    # 3. 最後にまとめてイベントループを開始（これで全ウィンドウが同時に開く）
    root.mainloop()

def remind_with_pointer(
    image_path,
    task_name,
    priority_label,
    remind_time,
    text_x=800,
    text_y=400,
    text_w=450,
    text_h=240,
    adjust_mode=False,
    custom_text=None
):
    root = tk.Tk()
    root.withdraw()

    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()

    pos = {"x": text_x, "y": text_y, "drag_start_x": 0, "drag_start_y": 0}
    anim_job = None  # アニメーションタイマー管理用

    def close_all(event=None):
        if anim_job is not None:
            root.after_cancel(anim_job)
        if adjust_mode:
            print(f"\n【確定座標】 text_x={pos['x']}, text_y={pos['y']}\n")
        root.destroy()

    # --- 1. 画像ウィンドウ（静止画・GIF両対応） ---
    img_win = tk.Toplevel(root)
    #パス加工
    path_name = image_path.split("/")
    img_win.title(path_name[len(path_name) - 1])
    img_win.configure(bg="black")
    img_win.attributes("-topmost", True)
    img_win.geometry(f"{screen_w}x{screen_h}+0+0")

    img = Image.open(image_path)
    ratio = min(screen_w / img.width, screen_h / img.height)
    new_size = (int(img.width * ratio), int(img.height * ratio))

    # 全フレームを読み込んでリサイズ（静止画なら1フレームだけ入る）
    frames = []
    durations = []
    for frame in ImageSequence.Iterator(img):
        resized = frame.convert("RGBA").resize(new_size, Image.Resampling.LANCZOS)
        frames.append(ImageTk.PhotoImage(resized))
        # フレームごとの表示時間(ミリ秒)を取得（未設定なら100ms）
        durations.append(frame.info.get("duration", 100) or 100)

    img_label = tk.Label(img_win, image=frames[0], bg="black", borderwidth=0)
    img_label.pack(expand=True)

    # 複数フレーム（アニメーションGIF）の場合のみループ再生を開始
    if len(frames) > 1:
        def update_frame(idx=0):
            nonlocal anim_job
            img_label.config(image=frames[idx])
            next_idx = (idx + 1) % len(frames)
            anim_job = root.after(durations[idx], update_frame, next_idx)

        update_frame(0)

    # --- 2. タスク内容のテキストウィンドウ ---
    # 優先度に応じた色を取得
    color_cfg = PRIORITY_COLORS.get(priority_label, DEFAULT_COLOR)

    txt_win = tk.Toplevel(root)
    txt_win.title("Task Detail")
    txt_win.attributes("-topmost", True)
    # 枠線の色も優先度に合わせる
    txt_win.configure(bg="#fffbe6", highlightbackground=color_cfg["border"], highlightthickness=4)
    txt_win.geometry(f"{text_w}x{text_h}+{pos['x']}+{pos['y']}")

    # custom_text があればそれを表示、なければ通常のタスク通知を表示
    if custom_text:
        display_text = custom_text
    else:
        display_text = (
            f"【リマインド通知】\n\n"
            f"タスク：{task_name}\n"
            f"優先度：{priority_label}\n"
            f"時間　：{remind_time}"
        )

    txt_label = tk.Label(
        txt_win,
        text=display_text,
        font=("Hiragino Sans", 18, "bold"),
        bg="#fffbe6",
        fg=color_cfg["fg"],  # ← ここで優先度別の文字色を適用
        justify="left",
        padx=20,
        pady=10
    )
    txt_label.pack(expand=True, fill="both")


    def update_position(new_x, new_y):
        pos["x"] = new_x
        pos["y"] = new_y
        txt_win.geometry(f"{text_w}x{text_h}+{pos['x']}+{pos['y']}")
        if coord_label:
            coord_label.config(text=f"text_x={pos['x']}, text_y={pos['y']}")

    def on_drag_start(event):
        pos["drag_start_x"] = event.x
        pos["drag_start_y"] = event.y

    def on_drag_motion(event):
        dx = event.x - pos["drag_start_x"]
        dy = event.y - pos["drag_start_y"]
        update_position(txt_win.winfo_x() + dx, txt_win.winfo_y() + dy)

    def on_arrow_key(dx, dy):
        update_position(pos["x"] + dx, pos["y"] + dy)

    # txt_label.bind("<Button-1>", on_drag_start)
    # txt_label.bind("<B1-Motion>", on_drag_motion)

    def jump_to_link():
        url = "file:///Users/hw25a007/Desktop/GitHub/Programing_4_HW25A007/programing4/TaskTool/TaskTool.html"
        subprocess.Popen(["open", url])
        close_all()

    close_btn = tk.Button(
        txt_win,
        text="タスク管理サイトへ",
        font=("Hiragino Sans", 13, "bold"),
        command=jump_to_link,
    )
    # close_btn.bind("<Button-1>", lambda e:jump_to_link("file:///Users/hw25a007/Desktop/GitHub/Programing_4_HW25A007/programing4/TaskTool/TaskTool.html"))
    close_btn.pack(pady=(0, 10))

    img_win.bind("<Escape>", close_all)
    txt_win.bind("<Escape>", close_all)
    # if not adjust_mode:
    #     img_label.bind("<Button-1>", close_all)

    img_win.protocol("WM_DELETE_WINDOW", close_all)
    txt_win.protocol("WM_DELETE_WINDOW", close_all)

    img_win.lift()
    txt_win.lift()
    txt_win.focus_force()

    root.mainloop()


# 画像とテキスト位置のパターン一覧（好きなだけ追加可能）
REMIND_PATTERNS = [
    {
        "image_path": resource_path(os.path.join(IMAGE_DIR,"eureka!.jpeg")),
        "text_x": 930,
        "text_y": 220,
        "text_w": 450,
        "text_h": 240,
    },
    {
        "image_path": resource_path(os.path.join(IMAGE_DIR,"Just_Do_it.gif")),
        "text_x": 250,
        "text_y": 325,
        "text_w": 450,
        "text_h": 240,
    },
    {
        "image_path": resource_path(os.path.join(IMAGE_DIR,"anger_this.jpeg")),
        "text_x": 1017,
        "text_y": 105,
        "text_w": 450,
        "text_h": 240,
    },
    # 3つ目以降も同じ形式で追加できます
]

# 優先度ごとの文字色・枠線色設定（薄い黄色背景 #fffbe6 で見やすい濃いめの色）
PRIORITY_COLORS = {
    "高": {"fg": "#cf1322", "border": "#ff4d4f"},  # 赤系
    "中": {"fg": "#d46b08", "border": "#fa8c16"},  # オレンジ系
    "低": {"fg": "#0958d9", "border": "#1890ff"},  # 青系
}
DEFAULT_COLOR = {"fg": "#222222", "border": "#8c8c8c"}  # その他（グレー系）


def remind_random(
    task_name=None,
    priority_label=None,
    remind_time=None,
    pattern_index=None,  # Noneならランダム、数字(0, 1...)を指定するとそのパターンを固定表示
    adjust_mode=False,
    custom_text=None
):
    if pattern_index is not None:
        pattern = REMIND_PATTERNS[pattern_index]
    else:
        pattern = random.choice(REMIND_PATTERNS)

    remind_with_pointer(
        image_path=pattern["image_path"],
        task_name=task_name,
        priority_label=priority_label,
        remind_time=remind_time,
        text_x=pattern["text_x"],
        text_y=pattern["text_y"],
        text_w=pattern.get("text_w", 450),
        text_h=pattern.get("text_h", 240),
        adjust_mode=adjust_mode,
        custom_text=custom_text
    )
import subprocess
import mysql.connector
import time
import datetime
import sqlAction
import tkinter as tk
from PIL import Image, ImageTk

#Macへ通知を飛ばす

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
        label.bind("<Button-1>", lambda e, w=win: close_window(w))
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
    adjust_mode=False  # Trueにすると座標表示＆ターミナル出力が有効になる
):
    root = tk.Tk()
    root.withdraw()

    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()

    # 現在の座標を保持
    pos = {"x": text_x, "y": text_y, "drag_start_x": 0, "drag_start_y": 0}

    def close_all(event=None):
        if adjust_mode:
            print(f"\n【確定座標】 text_x={pos['x']}, text_y={pos['y']}\n")
        root.destroy()

    # --- 1. 画像ウィンドウ（背景・最大化） ---
    img_win = tk.Toplevel(root)
    img_win.title("Remind Image")
    img_win.configure(bg="black")
    img_win.attributes("-topmost", True)
    img_win.geometry(f"{screen_w}x{screen_h}+0+0")

    img = Image.open(image_path)
    ratio = min(screen_w / img.width, screen_h / img.height)
    new_size = (int(img.width * ratio), int(img.height * ratio))
    img = img.resize(new_size, Image.Resampling.LANCZOS)
    tk_img = ImageTk.PhotoImage(img)

    img_label = tk.Label(img_win, image=tk_img, bg="black", borderwidth=0)
    img_label.pack(expand=True)

    # --- 2. タスク内容のテキストウィンドウ ---
    txt_win = tk.Toplevel(root)
    txt_win.title("Task Detail")
    txt_win.attributes("-topmost", True)
    txt_win.configure(bg="#fffbe6", highlightbackground="#ff4d4f", highlightthickness=4)
    txt_win.geometry(f"{text_w}x{text_h}+{pos['x']}+{pos['y']}")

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
        fg="#222222",
        justify="left",
        padx=20,
        pady=10
    )
    txt_label.pack(expand=True, fill="both")

    # 調整モード用：現在の座標を表示するラベル
    coord_label = None
    if adjust_mode:
        coord_label = tk.Label(
            txt_win,
            text=f"ドラッグまたは矢印キーで移動 | text_x={pos['x']}, text_y={pos['y']}",
            font=("Hiragino Sans", 12),
            bg="#ffe58f",
            fg="#d4380d"
        )
        coord_label.pack(fill="x", padx=5, pady=(0, 5))

    # 座標更新処理
    def update_position(new_x, new_y):
        pos["x"] = new_x
        pos["y"] = new_y
        txt_win.geometry(f"{text_w}x{text_h}+{pos['x']}+{pos['y']}")
        if coord_label:
            coord_label.config(text=f"text_x={pos['x']}, text_y={pos['y']}")

    # マウスドラッグでの移動
    def on_drag_start(event):
        pos["drag_start_x"] = event.x
        pos["drag_start_y"] = event.y

    def on_drag_motion(event):
        dx = event.x - pos["drag_start_x"]
        dy = event.y - pos["drag_start_y"]
        update_position(txt_win.winfo_x() + dx, txt_win.winfo_y() + dy)

    # 矢印キーでの1px微調整（Shift+矢印で10px移動）
    def on_arrow_key(dx, dy):
        update_position(pos["x"] + dx, pos["y"] + dy)

    for widget in (txt_win, txt_label):
        widget.bind("<Button-1>", on_drag_start)
        widget.bind("<B1-Motion>", on_drag_motion)

    txt_win.bind("<Up>", lambda e: on_arrow_key(0, -1))
    txt_win.bind("<Down>", lambda e: on_arrow_key(0, 1))
    txt_win.bind("<Left>", lambda e: on_arrow_key(-1, 0))
    txt_win.bind("<Right>", lambda e: on_arrow_key(1, 0))
    txt_win.bind("<Shift-Up>", lambda e: on_arrow_key(0, -10))
    txt_win.bind("<Shift-Down>", lambda e: on_arrow_key(0, 10))
    txt_win.bind("<Shift-Left>", lambda e: on_arrow_key(-10, 0))
    txt_win.bind("<Shift-Right>", lambda e: on_arrow_key(10, 0))

    close_btn = tk.Button(
        txt_win,
        text="確認して閉じる (Esc)",
        font=("Hiragino Sans", 13, "bold"),
        command=close_all
    )
    close_btn.pack(pady=(0, 10))

    img_win.bind("<Escape>", close_all)
    txt_win.bind("<Escape>", close_all)
    # 調整モード中は誤クリックで閉じないよう、画像クリック終了を無効化
    if not adjust_mode:
        img_label.bind("<Button-1>", close_all)

    img_win.protocol("WM_DELETE_WINDOW", close_all)
    txt_win.protocol("WM_DELETE_WINDOW", close_all)

    img_win.lift()
    txt_win.lift()
    txt_win.focus_force()

    root.mainloop()




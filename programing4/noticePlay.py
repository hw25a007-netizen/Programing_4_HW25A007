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



def show_always_on_top(image_path, max_size=(800, 800)):
    root = tk.Tk()
    root.title("Image Viewer")

    # 1. 常に最前面に固定する
    root.attributes("-topmost", True)
    root.attributes("-fullscreen", True)

    # 2. 画像を読み込み、大きすぎる場合は画面に収まるようリサイズ
    img = Image.open(image_path)
    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    tk_img = ImageTk.PhotoImage(img)

    # 3. ラベルに画像を貼ってウィンドウサイズを合わせる
    label = tk.Label(root, image=tk_img, borderwidth=0)
    label.pack()

    # 4. Escキー または ウィンドウクリックで閉じられるようにする（任意）
    root.bind("<Escape>", lambda e: root.destroy())
    label.bind("<Button-1>", lambda e: root.destroy())

    # 起動時にフォーカスを強制的に奪う
    root.lift()
    root.focus_force()

    root.mainloop()



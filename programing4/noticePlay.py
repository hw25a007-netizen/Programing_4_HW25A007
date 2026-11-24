import subprocess
import mysql.connector
import time
import datetime
import sqlAction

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


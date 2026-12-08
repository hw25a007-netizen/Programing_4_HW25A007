import subprocess
import mysql.connector
import time
import datetime
import sqlAction
import noticePlay

#毎分発火するメインスクリプト

import datetime
import sqlAction
import noticePlay

PRIORITY_LABEL = {1: "高", 2: "中", 3: "低"}

#毎分発火するメインスクリプト
#発火する時刻（24時間表記・複数指定OK）
REGISTER_PROMPT_TIMES = ["10:00","12:00","14:00","17:00","20:00"]

now = datetime.datetime.now()
current_hm = now.strftime("%H:%M")

print("")
print(now.strftime("<======= Running : %Y/%m/%d %H:%M =========>"))

# 1. 指定時刻になったらタスク登録を促す通知を発火
if current_hm in REGISTER_PROMPT_TIMES:
    noticePlay.play("タスク管理", "今日のタスクを登録しましょう！", "定期リマインド", "Sosumi")
    noticePlay.remind_random(
        priority_label="高",  # 赤枠・赤文字で目立たせる場合
        custom_text="【タスク登録しよう！！】\n\n新しいタスクない？\n今のうちに登録しておきましょう！"
    )

for name, priority, remind in sqlAction.mysql_RemindCheck():
    label = PRIORITY_LABEL.get(priority, "不明")
    noticePlay.play(name, f"優先度: {label}", "リマインド", "Sosumi")
    
    # 指差し画像＋タスクウィンドウを同時出力（text_x, text_y で指先に合わせる）
    noticePlay.remind_random(
        task_name=name,
        priority_label=label,
        remind_time=remind,
        pattern_index=None,
    )


print("\n<========= Running End ==========>")


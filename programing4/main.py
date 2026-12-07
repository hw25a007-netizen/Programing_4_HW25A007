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
print("")
print(datetime.datetime.now().strftime("<======= Running : %Y/%m/%d %H:%M =========>"))
# sqlAction.mysql_ShowTask()   # デバッグ表示が不要なら削除可

for name, priority, remind in sqlAction.mysql_RemindCheck():
    label = PRIORITY_LABEL.get(priority, "不明")
    noticePlay.play(name, f"優先度: {label}", "リマインド", "Sosumi")
    
    # 指差し画像＋タスクウィンドウを同時出力（text_x, text_y で指先に合わせる）
    noticePlay.remind_with_pointer(
        image_path="/Users/hw25a007/Pictures/eureka!.jpeg",
        task_name=name,
        priority_label=label,
        remind_time=remind,
        text_x=927,  # 指先のX座標に合わせて数値を変更
        text_y=215,   # 指先のY座標に合わせて数値を変更
        adjust_mode=False
    )


print("\n<========= Running End ==========>")


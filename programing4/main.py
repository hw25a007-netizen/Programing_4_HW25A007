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

sqlAction.mysql_ShowTask()   # デバッグ表示が不要なら削除可

for name, priority, remind in sqlAction.mysql_RemindCheck():
    label = PRIORITY_LABEL.get(priority, "不明")
    noticePlay.play(name, f"優先度: {label}", "リマインド", "Sosumi")
    noticePlay.popup(name, label, remind)

print("\n<========= Running End ==========>")
noticePlay.show_always_on_top('/Users/hw25a007/Pictures/eureka!.jpeg',(1600,1600))


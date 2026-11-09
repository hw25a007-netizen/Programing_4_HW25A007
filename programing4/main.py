import subprocess
import mysql.connector
import time
import datetime
import sqlAction
import noticePlay

#毎分発火するメインスクリプト

# <============ Run ==================>
print("")
now = time.ctime()
cnvtime = time.strptime(now)
print(time.strftime("<======= Running : %Y/%m/%d %H:%M =========>",cnvtime))

#通知
#実行確認通知
# send_notification(
#     title="(デバッグ)データ参照開始",
#     message="",
#     subtitle="定期実行成功",
#     sound="Ping"
# )

#SQL操作
sqlAction.mysql_ShowTask()
tapple = sqlAction.mysql_RemindCheck()
print(tapple)

#リマインド時間なら通知を発火
if(tapple[0] != ""):
    noticePlay.play(tapple[0],tapple[1],tapple[2],tapple[3])

noticePlay.popup(tapple[0],tapple[1],tapple[2])

#mysql_AllReset()

print("\n<========= Running End ==========>")


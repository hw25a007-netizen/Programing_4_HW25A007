import mysql.connector
import time
import datetime

#MySQL操作をする

#タスク表示
def mysql_ShowTask():
    # 1. MySQLサーバーへ接続
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    # 4. データ取得 (SELECT)
    cursor.execute("SELECT * FROM Tasks")
    results = cursor.fetchall()
    for row in results:
        print(row)
    print("end")

    # 7. 接続を閉じる
    cursor.close()
    conn.close()

    #データを返却
    return results


#タスク追加
def mysql_AddTask(name, priority, remind):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    # remind が None なら NULL として入る（プレースホルダのメリット）
    cursor.execute(
        "INSERT INTO Tasks VALUES(NULL, %s, %s, %s, DEFAULT,0)",
        (name, priority, remind)
    )
    conn.commit()

    cursor.close()
    conn.close()


#タスク削除
def mysql_DeleteTask(task_id):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    cursor.execute("SELECT task_name FROM Tasks WHERE task_id = %s", (task_id,))
    row = cursor.fetchone()
    task_name = row[0] if row else ""   # タプルのリストではなく文字列で返す
    cursor.execute("DELETE FROM Tasks WHERE task_id = %s", (task_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return task_name

#タスク完了
def mysql_SubmitTask(task_id,comlpete = 1):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    cursor.execute("SELECT task_name FROM Tasks WHERE task_id = %s", (task_id,))
    row = cursor.fetchone()
    task_name = row[0] if row else ""   # タプルのリストではなく文字列で返す
    cursor.execute("UPDATE Tasks SET task_complete = %s WHERE task_id = %s", (comlpete,task_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return task_name

#タスクのリマインドを参照・比較
def mysql_RemindCheck():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    # 現在の「分」の範囲 [start, end) を作る
    start = datetime.datetime.now().replace(second=0, microsecond=0)
    end = start + datetime.timedelta(minutes=1)

    cursor.execute(
        "SELECT task_name, task_prio, task_remindTime FROM Tasks "
        "WHERE task_remindTime IS NOT NULL AND task_remindTime >= %s AND task_remindTime < %s AND task_complete = 0",
        (start, end)
    )
    results = cursor.fetchall()   # [(name, priority, remind_date), ...] 該当なしなら []

    cursor.close()
    conn.close()
    return results
        

#タスクリセット(デバッグ用)
def mysql_AllReset():
    # 1. MySQLサーバーへ接続
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    cursor.execute("DELETE FROM Tasks")
    cursor.execute("ALTER TABLE Tasks AUTO_INCREMENT = 1")
    conn.commit()

    # 7. 接続を閉じる
    cursor.close()
    conn.close()

    #リセットログ
    print("テーブルをリセットしました")
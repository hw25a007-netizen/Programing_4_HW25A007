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

#タスク名のみ参照
def mysql_ShowTaskName(id):
    # 1. MySQLサーバーへ接続
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            database="Task_ScheduleData",
        )
        cursor = conn.cursor()
    
        # 4. データ取得 (SELECT)
        cursor.execute("SELECT task_name FROM Tasks WHERE task_id = id")
        results = cursor.fetchall()
    
        # 7. 接続を閉じる
        cursor.close()
        conn.close()
    
        #データを返却
        return results

#タスク追加
def mysql_AddTask(name,priority,remind):
    # 1. MySQLサーバーへ接続
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    cursor.execute("INSERT INTO Tasks VALUES(NULL,'%s',%d,'%s',DEFAULT)" % (name,priority,remind))
    conn.commit()

    # 7. 接続を閉じる
    cursor.close()
    conn.close()

#タスク削除
def mysql_DeleteTask(id):
    # 1. MySQLサーバーへ接続
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    task_name = cursor.execute(f"SELECT task_name FROM Tasks WHERE task_id={id}")
    cursor.execute(f"DELETE FROM Tasks WHERE task_id={id}")
    conn.commit()

    # 7. 接続を閉じる
    cursor.close()
    conn.close()

    print (f"taskname : {task_name}")
    return task_name

#タスクのリマインドを参照・比較
def mysql_RemindCheck():
    # 1. MySQLサーバーへ接続
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        database="Task_ScheduleData",
    )
    cursor = conn.cursor()

    #リマインド抽出参照
    #比較用型変換
    current = time.localtime(time.time())
    strTime = ("%d-%s-%s-%s-%s" % (
        current.tm_year,
        format(current.tm_mon,"02d"),
        format(current.tm_mday,"02d"),
        format(current.tm_hour,"02d"),
        format(current.tm_min,"02d")
    ))

    query = "","","",""
    # cursor.execute("insert into Tasks values(NULL,'通知テスト',2,'%s',DEFAULT)" % strTime)
    cursor.execute("SELECT * FROM Tasks")
    results = cursor.fetchall()
    for row in results:
        print(row[3].strftime('%Y-%m-%d-%H-%M'))
        print(strTime)
        #リマインド発火
        if(strTime == row[3].strftime('%Y-%m-%d-%H-%M')):
            query = row[1],row[2],row[3],"Sosumi"
            
    # 7. 接続を閉じる
    cursor.close()
    conn.close()

    #クエリ作成
    return query
        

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
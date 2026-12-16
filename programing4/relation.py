import subprocess
import mysql.connector
from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback 
import datetime
import sqlAction

#htmlとの送受信

app = Flask(__name__)
CORS(app)  # HTMLファイルからのアクセスを許可する設定（CORS対策）

#API設定
# ① 登録ボタンが押されたときの窓口
import traceback

@app.route('/api/tasks', methods=['POST'])
def add_task_api():
    try:
        data = request.get_json()
        
        # HTML（JavaScript）から届いたデータ
        task_name = data.get('task_name')
        priority = data.get('priority')
        remind_date = data.get('remind_date')  # 未入力ならNone

        if remind_date:
            remind_date = remind_date.replace('T', ' ')  # HTML形式の日時をMySQL用に変換

        print(f"--- [デバッグ] HTMLから届いた値: {task_name}, {priority}, {remind_date} ---")

        match(priority):
            case "高":
                priority = 1
            case "中":
                priority = 2
            case "低":
                priority = 3

        # ★ あなたの既存の「登録用関数」を実行
        # ※もし関数名や引数の順番が違う場合は、お持ちの関数に合わせて書き換えてください！
        sqlAction.mysql_AddTask(task_name, priority, remind_date)
        
        return jsonify({'status': 'success'}), 201

    except Exception as e:
        print("====== [重要] POST（登録）処理でエラーが発生しました ======")
        traceback.print_exc()
        print("========================================================")
        return jsonify({"error": str(e)}), 500



@app.route('/api/tasks', methods=['GET'])
def get_tasks_api():
    # 既存の参照関数を実行（タプルのリストが返ってくる）
    raw_tasks = sqlAction.mysql_ShowTask() 
    
    tasks_list = []
    
    # データの形に合わせて、タプルを辞書型に綺麗に詰め替える
    for row in raw_tasks:
        # row[0]: id, row[1]: task_name, row[2]: priority, row[3]: remind_date, row[4]: created_at
        remind_str = row[3].strftime('%Y%m%d%H%M') if row[3] else None

        tasks_list.append({
            "id": row[0],
            "task_name": row[1],
            "priority": row[2],
            "remind_date": remind_str,   # 未設定なら null
            "completed" : row[5]
        })
        
    # 綺麗に整形したデータをJSONとしてHTMLに返却
    return jsonify(tasks_list), 200


@app.route('/api/tasks', methods=['DELETE'])
def delete_task_api():
    try:
        data = request.get_json()
        
        # HTML（JavaScript）から届いたデータ
        task_id = data.get('task_id')

        print(f"--- [デバッグ] HTMLから届いた値: {task_id} ---")

        task_name = sqlAction.mysql_DeleteTask(task_id)
        print("task_name : ",task_name)
        
        return jsonify({'status': 'success','name':task_name}), 201

    except Exception as e:
        print("====== [重要] DELETE 処理でエラーが発生しました ======")
        traceback.print_exc()
        print("========================================================")
        return jsonify({"error": str(e)}), 500

@app.route('/api/tasks', methods=['PATCH'])
def submit_task_api():
    try:
        data = request.get_json()
        
        # HTML（JavaScript）から届いたデータ
        task_id = data.get('task_id')

        print(f"--- [デバッグ] HTMLから届いた値: {task_id} ---")

        task_name = sqlAction.mysql_SubmitTask(task_id,1)
        print("task_name : ",task_name)
        
        return jsonify({'status': 'success','name':task_name}), 201

    except Exception as e:
        print("====== [重要] SUBMIT 処理でエラーが発生しました ======")
        traceback.print_exc()
        print("========================================================")
        return jsonify({"error": str(e)}), 500



if __name__ == '__main__':
    app.run(debug=True, port=5000)

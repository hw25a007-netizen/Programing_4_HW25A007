// JavaScript

const API_URL = 'http://localhost:5000/api/tasks';
const dialog = document.getElementById('delete-dialog');
const taskList = document.getElementById('taskList');

let delete_id = -1;
let tasks_json;
let sort_mode = {
    mode: 0,
    asc: 1
}


// ページを開いたときに、自動でMySQLのデータを読み込む
window.addEventListener('DOMContentLoaded', loadTasks);

// タスクデータ取得
// 参照：Python経由でMySQLからタスク一覧を取得して画面に表示
async function loadTasks() {
    try {
        const response = await fetch(API_URL);
        tasks_json = await response.json();

        showTask();
    } catch (error) {
        console.error('データの取得に失敗しました:', error);
    }
}

//タスク表示
function showTask() {
    taskList.innerHTML = ''; // 画面を一度リセット
    if (Array.isArray(tasks_json)) {
        tasks_json.forEach(task => {
            const li = document.createElement('li');
            // データを表示用に加工
            priority = ""
            switch (task.priority) {
                case 1:
                    priority = "高";
                    break;
                case 2:
                    priority = "中";
                    break;
                case 3:
                    priority = "低";
                    break;

                default:
                    console.error(`未定の優先度データ ${task.priority}`);
            }

            splitDate = String(task.remind_date).match(/.{2}/g);
            remind = `${splitDate[0]}${splitDate[1]}/${splitDate[2]}/${splitDate[3]}  ${splitDate[4]}:${splitDate[5]}`

            // Python側で設定したキー名（task_name, priority, remind_date）で表示
            li.innerHTML = `
        <div class='text-data'>
            <strong>${task.task_name}</strong> [優先度: ${priority}]<br>
            <small>リマインド: ${remind}</small>
        </div>
        <button onclick="delete_check_dialog('${task.task_name}',${task.id})" class='delete-button'>削除</button>
        `;
            taskList.appendChild(li);
        });
    }
}

//タスクデータ並び替え
function taskOrder() {
    if (Array.isArray(tasks_json)) {
        tasks_json.sort((a, b) => {
            console.log(`a : ${a.id},b : ${b.id}`);
        })
        showTask();
        console.log("desc order");
    }
}

document.getElementById('sort').addEventListener('click', (e) => {
    //ソートモード切り替え
    id = Number(e.target.id);
    console.log(id);
    sort_mode.asc = (id != sort_mode.mode) ? 1 : sort_mode.asc * -1;
    sort_mode.mode = id;

    //ソートモードに対応して並び替え
    console.log(`mode : ${sort_mode.mode},asc : ${sort_mode.asc}`)
    tasks_json.sort((a, b) => {
        console.log(`a : ${a.id},b : ${b.id}`);
        switch (sort_mode.mode) {
            case 0:
                return (sort_mode.asc > 0) ? a.id - b.id : b.id - a.id;
            case 1:
                return (sort_mode.asc > 0) ? a.remind_date - b.remind_date : b.remind_date - a.remind_date;
            case 2:
                return (sort_mode.asc > 0) ? a.priority - b.priority : b.priority - a.priority;

            default:
                console.warn("ソートモードが未定です");
        }

    })

    //ラジオボタン処理
    for (button of document.getElementById('sort').children) {
        button.classList.remove("asc");
        button.classList.remove("desc");
    }
    e.target.classList.add((sort_mode.asc > 0) ? "asc" : "desc");
    showTask();
});


// ─── 2. 登録：フォーム送信時にPythonの登録関数を呼び出す ───
document.getElementById('taskForm').addEventListener('submit', async function (e) {
    e.preventDefault();

    const taskData = {
        task_name: document.getElementById('taskName').value,
        priority: document.getElementById('priority').value,
        remind_date: document.getElementById('remindDate').value || null
    };

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(taskData)
        });

        if (response.ok) {
            document.getElementById('taskForm').reset();
            document.getElementById('priority').value = "中";
            loadTasks(); // 登録が成功したら、一覧を最新の状態に更新する
        } else {
            alert('登録に失敗しました。');
        }
    } catch (error) {
        console.error('通信エラー:', error);
    }
});

//削除確認ダイアログ
function delete_check_dialog(name, id) {
    //削除対象のidを保持
    delete_id = id;

    //ダイアログのテキストブロック取得
    text = document.getElementById('check-text');

    //テキストブロックへタスク名を配置
    if (text.children[0]) {
        text.removeChild(text.firstElementChild);
    }
    check_text = document.createElement('p');
    check_text.innerHTML = `${name} を削除しますか？`;
    text.appendChild(check_text);

    //ダイアログ発火
    dialog.showModal();
}

//削除確認の結果取得
dialog.addEventListener('close', (e) => {
    result = dialog.returnValue;
    if (result) {
        if (result === "submit") {
            taskDelete();
        } else if (result === "cancel") {

        }
        e.preventDefault();
    }
})

//タスク削除
async function taskDelete() {
    const taskData = {
        task_id: delete_id
    };

    try {
        const response = await fetch(API_URL, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(taskData)
        });
        data = await response.json();

        if (response.ok) {
            loadTasks();
            alert(`${data.name} を削除しました`);
        } else {
            alert('削除に失敗しました。');
        }
    } catch (error) {
        console.error('通信エラー:', error);
    }

};
// JavaScript

const API_URL = 'http://localhost:5000/api/tasks';
const dialog = document.getElementById('delete-dialog');
// ─── 1. 参照：Python経由でMySQLからタスク一覧を取得して画面に表示 ───
// 参照：Python経由でMySQLからタスク一覧を取得して画面に表示
async function loadTasks() {
    try {
        const response = await fetch(API_URL);
        const tasks = await response.json();

        const taskList = document.getElementById('taskList');
        taskList.innerHTML = ''; // 画面を一度リセット

        if (tasks && Array.isArray(tasks)) {
            tasks.forEach(task => {
                const li = document.createElement('li');
                // Python側で設定したキー名（task_name, priority, remind_date）で表示
                li.innerHTML = `
        <div class='text-data'>
            <strong>${task.task_name}</strong> [優先度: ${task.priority}]<br>
            <small>リマインド: ${task.remind_date}</small>
        </div>
        <button onclick="delete_check_dialog()" id='${task.id}' class='delete-button'>削除</button>
        `;
                taskList.appendChild(li);
            });
        }
    } catch (error) {
        console.error('データの取得に失敗しました:', error);
    }
}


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

// ページを開いたときに、自動でMySQLのデータを読み込む
window.addEventListener('DOMContentLoaded', loadTasks);

//削除確認ダイアログ
function delete_check_dialog() {
    //ダイアログのテキストブロック取得
    text = document.getElementById('check-text');

    //テキストブロックへタスク名を配置
    text.removeChild(text.firstElementChild);
    check_text = document.createElement('p');
    check_text.innerHTML = `aa`;
    text.appendChild(check_text);

    //ダイアログ発火
    dialog.showModal();
}

//削除確認の結果取得
dialog.addEventListener('close', () => {
    result = dialog.returnValue;
    if (result) {
        if (result === "submit") {

        } else if (result === "cancel") {

        }
    }
})

//タスク削除
async function taskDelete(event) {
    event.preventDefault();

    const taskData = {
        task_id: event.target.id
    };

    alert(taskData, ' を削除します');

    // try {
    //     const response = await fetch(API_URL, {
    //         method: 'DELETE',
    //         headers: { 'Content-Type': 'application/json' },
    //         body: JSON.stringify(taskData)
    //     });

    //     if (response.ok) {
    //         document.getElementById('taskForm').reset();
    //         document.getElementById('priority').value = "中";
    //         loadTasks(); // 登録が成功したら、一覧を最新の状態に更新する
    //         alert(`${response.name}削除しました`);
    //     } else {
    //         alert('削除に失敗しました。');
    //     }
    // } catch (error) {
    //     console.error('通信エラー:', error);
    // }
};
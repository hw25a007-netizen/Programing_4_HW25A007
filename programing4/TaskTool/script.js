// JavaScript

const API_URL = 'http://localhost:5000/api/tasks';
const delete_dialog = document.getElementById('delete-dialog');
const submit_dialog = document.getElementById('submit-dialog');
const taskList = document.getElementById('taskList');
const PRIORITY_LABEL = { 1: "高", 2: "中", 3: "低" };

let delete_id = -1;
let submit_id = -1;
let tasks_json;
let sort_mode = {
    mode: 0,
    asc: 1
}


// ページを開いたときに、自動でMySQLのデータを読み込む
window.addEventListener('DOMContentLoaded', loadTasks);

setInterval(showTask, 60 * 1000);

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

function formatRemind(v) {
    if (v === null) return 'なし';
    const s = String(v);
    return `${s.slice(0, 4)}/${s.slice(4, 6)}/${s.slice(6, 8)} ${s.slice(8, 10)}:${s.slice(10, 12)}`;
}

// リマインド時間が現在時刻を超過しているか
function isOverdue(v) {
    if (v === null || v === undefined) return false;   // 未設定は対象外
    const s = String(v);
    const remind = new Date(
        Number(s.slice(0, 4)),       // 年
        Number(s.slice(4, 6)) - 1,   // 月（0始まり）
        Number(s.slice(6, 8)),       // 日
        Number(s.slice(8, 10)),      // 時
        Number(s.slice(10, 12))      // 分
    );
    return remind < new Date();
}

function showTask() {
    taskList.innerHTML = ''; // 固定の空文字なので安全
    if (!Array.isArray(tasks_json)) return;

    tasks_json.forEach(task => {
        const priority = PRIORITY_LABEL[task.priority];
        if (!priority) console.error(`未定の優先度データ ${task.priority}`);

        const li = document.createElement('li');

        const info = document.createElement('div');
        info.className = 'text-data';

        const strong = document.createElement('strong');
        strong.textContent = task.task_name;

        const prio = document.createTextNode(` [優先度: ${priority ?? '不明'}]`);

        const small = document.createElement('small');
        small.textContent = `リマインド: ${formatRemind(task.remind_date)} ステータス:${task.completed ? "完了" : "未完了"}`;

        info.append(strong, prio, document.createElement('br'), small);

        const btn = document.createElement('button');
        btn.className = 'delete-button';
        btn.textContent = '削除';
        btn.addEventListener('click', () => {         // ← onclick文字列をやめる
            delete_check_dialog(task.task_name, task.id);
        });
        const sub = document.createElement('button');
        sub.className = 'submit';
        sub.textContent = '完了';

        if (!task.completed) {
            if (isOverdue(task.remind_date)) {
                li.classList.add('over');

            }
            sub.addEventListener('click', () => {         // ← onclick文字列をやめる
                submit_check_dialog(task.task_name, task.id);
            });
        } else {
            li.classList.add('completed');
            sub.classList.add('completed');
            sub.textContent = '完了済み';
        }

        li.append(info, sub, btn);
        taskList.appendChild(li);
    });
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
        // console.log(`a : ${a.id},b : ${b.id}`);
        switch (sort_mode.mode) {
            case 0:
                return (sort_mode.asc > 0) ? a.id - b.id : b.id - a.id;
            case 1:
                const na = a.remind_date === null, nb = b.remind_date === null;
                if (na || nb) return na - nb;   // 未設定は常に末尾
                return (sort_mode.asc > 0)
                    ? a.remind_date - b.remind_date
                    : b.remind_date - a.remind_date;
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
    delete_id = id;

    const text = document.getElementById('check-text');
    text.replaceChildren();                           // 既存の子要素をまとめて削除

    const p = document.createElement('p');
    p.textContent = `${name} を削除しますか？`;        // innerHTML → textContent
    text.appendChild(p);

    delete_dialog.showModal();
}

//削除確認の結果取得
delete_dialog.addEventListener('close', (e) => {
    result = delete_dialog.returnValue;
    if (result) {
        if (result === "submit") {
            taskDelete();
        } else if (result === "cancel") {

        }
        e.preventDefault();
    }
})

//完了確認ダイアログ
function submit_check_dialog(name, id) {
    submit_id = id;

    const text = document.getElementById('check-text-s');
    text.replaceChildren();                           // 既存の子要素をまとめて削除

    const p = document.createElement('p');
    p.textContent = `${name} 完了した？`;        // innerHTML → textContent
    text.appendChild(p);

    submit_dialog.showModal();
}

//完了確認の結果取得
submit_dialog.addEventListener('close', (e) => {
    result = submit_dialog.returnValue;
    if (result) {
        if (result === "submit") {
            taskSubmit();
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

//タスク完了
async function taskSubmit() {
    const taskData = {
        task_id: submit_id
    };

    try {
        const response = await fetch(API_URL, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(taskData)
        });
        data = await response.json();

        if (response.ok) {
            loadTasks();
        } else {
            alert('処理に失敗しました。');
        }
    } catch (error) {
        console.error('通信エラー:', error);
    }
};
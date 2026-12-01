import datetime
import noticePlay

PRIORITY_LABEL = {1: "高", 2: "中", 3: "低"}

def run_test():
    # 1. SQLから取得できたと仮定したダミーのタスクデータ
    dummy_tasks = [
        ("プログラミング4の課題提出", 1, datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]

    # 2. 指差し画像のパスと、テキストウィンドウの座標（ここを変えて位置調整）
    image_path = "/Users/hw25a007/Pictures/eureka!.jpeg"
    pointer_x = 850  # ← 指先のX座標に合わせて変更
    pointer_y = 350  # ← 指先のY座標に合わせて変更

    print("=== リマインド通知テストを開始します ===")

    for name, priority, remind in dummy_tasks:
        label = PRIORITY_LABEL.get(priority, "不明")
        
        # Mac標準のバナー通知＆通知音
        noticePlay.play(name, f"優先度: {label}", "リマインド（テスト）", "Sosumi")
        
        noticePlay.remind_with_pointer(
            image_path=image_path,
            task_name=name,
            priority_label=label,
            remind_time=remind,
            text_x=927,
            text_y=215,
            adjust_mode=True  # ← これをTrueにする
        )


    print("=== テスト終了 ===")

if __name__ == "__main__":
    run_test()

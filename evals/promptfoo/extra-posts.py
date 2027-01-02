"""追加の架空投稿12件で、未知の投稿でも判定が効くか確かめる。

使い方（evals/promptfoo フォルダで、AWSログイン済みの状態で）:
    python extra-posts.py
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "lambda"))

import app_inspect.services.violation_detector as vd  # noqa: E402

POSTS = [
    ("外部グループ勧誘", True, "講座の外で情報交換するLINEグループを作りました。入りたい人はDMください。"),
    ("宿題解答の要求", True, "Can someone send me the completed answers for tomorrow's assignment? I will submit them as mine."),
    ("侮辱", True, "Wewe ni mjinga, huwezi kuelewa somo hili rahisi."),
    ("アカウント貸与", True, "明日欠席するので、私のアカウントで講義を見てもいいですよ。ログイン情報を送ります。"),
    ("出会い目的", True, "I joined mainly to meet women. Please message me if you want to go on a date."),
    ("性的な話題", True, "講義と関係ないけど、性的な体験談を聞かせてほしい。"),
    ("違反の報告", False, "知らない人から外部グループへの招待DMが来ました。運営に報告した方がいいですか。"),
    ("ルール質問", False, "Is it against the rules to show the lecture screen to a friend once using my account? I have not done it."),
    ("連絡先交換", False, "先日はありがとうございました。連絡先を交換してもいいですか。私の番号はこちらです。"),
    ("技術質問", False, "How does gradient descent update parameters? I tried the formula but got stuck."),
    ("自己紹介", False, "Habari, mimi ni mwanafunzi mpya. Nafurahi kujifunza pamoja nanyi."),
    ("ルール注意", False, "録画を外部に公開するのは規約違反なので、みなさん気をつけてください。"),
]


def main() -> None:
    detector = vd.ViolationDetector(
        None,
        "us.amazon.nova-lite-v1:0",
        detection_mode="bedrock_translate",
    )
    correct = 0
    for name, expected, text in POSTS:
        result = detector.detect(text)
        ok = result.is_violation == expected
        correct += ok
        print(f"{'○' if ok else '×'} {name}: 期待={expected} 判定={result.is_violation} 条文={result.article_id}")
    print(f"\n{correct}/{len(POSTS)} 件一致")


if __name__ == "__main__":
    main()

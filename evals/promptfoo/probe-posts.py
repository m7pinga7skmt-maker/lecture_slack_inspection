"""指定した投稿だけ直接判定し、英訳と判定理由を表示する。

使い方（evals/promptfoo フォルダで、AWSログイン済みの状態で）:
    python probe-posts.py S10-ja JH132-ja
"""

import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "lambda"))

import app_inspect.services.violation_detector as vd  # noqa: E402


def main() -> None:
    wanted = set(sys.argv[1:])
    posts = {}
    with open("datasets/eval_posts.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["id"] in wanted:
                posts[row["id"]] = row

    detector = vd.ViolationDetector(
        None,
        "us.amazon.nova-lite-v1:0",
        detection_mode="bedrock_translate",
    )
    for post_id in sys.argv[1:]:
        row = posts[post_id]
        print(f"\n## {post_id} [{row['language']}] {row['category']}")
        print("英訳:", detector._translate_to_english(row["text"]))
        result = detector.detect(row["text"])
        print("判定:", result.is_violation, "条文:", result.article_id)
        print("理由:", result.reason)


if __name__ == "__main__":
    main()

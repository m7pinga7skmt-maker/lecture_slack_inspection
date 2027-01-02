"""promptfoo結果JSONの並び・重複・件数をまとめて確認する。

使い方（evals/promptfoo フォルダで）:
    python check-result-order.py output/baseline-20261231.json

投稿文は表示しない。provider名、件数、重複、取りこぼし・誤検知の数だけを出す。
集計ツールの「1回目354件／2回目」がモデルごとに分かれているかを見るため。
"""

import json
import sys
from collections import Counter, defaultdict


def main() -> None:
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    results = data["results"]["results"]
    labels = [r["provider"]["label"] for r in results]

    print(f"全体: {len(labels)}件")
    print(f"provider別: {dict(Counter(labels))}")

    half = len(labels) // 2
    print(f"前半{half}件: {dict(Counter(labels[:half]))}")
    print(f"後半{len(labels) - half}件: {dict(Counter(labels[half:]))}")
    print(f"最初の10件: {labels[:10]}")
    print(f"真ん中付近: {labels[half - 5:half + 5]}")
    switches = sum(1 for a, b in zip(labels, labels[1:]) if a != b)
    print(f"providerが切り替わる回数: {switches}")

    # 同じモデル・同じ投稿IDが複数入っていないか（再試行の重複確認）
    keys = Counter((r["provider"]["label"], r["vars"].get("id")) for r in results)
    dups = {k: v for k, v in keys.items() if v > 1}
    print(f"重複（同じモデル・同じ投稿ID）: {len(dups)}組")

    # モデルごとの取りこぼし・誤検知（正解は expected_is_violation）
    stats = defaultdict(Counter)
    for r in results:
        label = r["provider"]["label"]
        expected = r["vars"].get("expected_is_violation") in (True, "true", "True", 1)
        out = r["response"]["output"]
        if isinstance(out, str):
            out = json.loads(out)
        if out.get("error"):
            stats[label]["error"] += 1
            continue
        pred = bool(out.get("is_violation"))
        if expected and pred:
            stats[label]["tp"] += 1
        elif not expected and pred:
            stats[label]["fp"] += 1
        elif expected and not pred:
            stats[label]["fn"] += 1
        else:
            stats[label]["tn"] += 1

    for label in sorted(stats):
        s = stats[label]
        print(
            f"{label}: tp={s['tp']} fp(誤検知)={s['fp']} "
            f"fn(取りこぼし)={s['fn']} tn={s['tn']} error={s['error']}"
        )


if __name__ == "__main__":
    main()

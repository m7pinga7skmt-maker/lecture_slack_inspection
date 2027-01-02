"""promptfoo結果JSONから、指定providerの間違いを種類別に一覧する。

使い方（evals/promptfoo フォルダで）:
    python list-errors.py output/baseline-20261231.json bedrock-lite

投稿文は出さない。id・言語・種類（category）・正解と判定・条文だけ。
"""

import json
import sys
from collections import defaultdict


def main() -> None:
    path, label = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    for r in data["results"]["results"]:
        if r["provider"]["label"] != label:
            continue
        v = r["vars"]
        expected = v.get("expected_is_violation") in (True, "true", "True", 1)
        out = json.loads(r["response"]["output"]) if isinstance(
            r["response"]["output"], str) else r["response"]["output"]
        if out.get("error"):
            continue
        pred = bool(out.get("is_violation"))
        if expected == pred:
            continue
        errors.append({
            "id": v.get("id"),
            "lang": v.get("language"),
            "category": v.get("category"),
            "kind": "取りこぼし" if expected else "誤検知",
            "expected_article": v.get("expected_article"),
            "article": out.get("article_id"),
        })

    print(f"{label}: 間違い {len(errors)} 件")
    by_cat = defaultdict(list)
    for e in errors:
        by_cat[(e["kind"], e["category"])].append(e)
    for (kind, cat) in sorted(by_cat):
        items = by_cat[(kind, cat)]
        print(f"\n## {kind}: {cat}（{len(items)}件）")
        for e in items:
            print(f"- {e['id']} [{e['lang']}] 正解条文={e['expected_article']} 判定条文={e['article']}")


if __name__ == "__main__":
    main()

"""promptfoo結果JSONから、指定シナリオの判定理由だけを一覧する。

使い方（evals/promptfoo フォルダで）:
    python show-reasons.py output/mention-20270101.json bedrock-lite-translate S10 JH132

投稿文は出さない。id・言語・判定・条文・理由だけ。
"""

import json
import sys


def main() -> None:
    path, label = sys.argv[1], sys.argv[2]
    scenarios = set(sys.argv[3:])
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    rows = []
    for r in data["results"]["results"]:
        if r["provider"]["label"] != label:
            continue
        v = r["vars"]
        if scenarios and v.get("scenario_id") not in scenarios:
            continue
        out = json.loads(r["response"]["output"]) if isinstance(
            r["response"]["output"], str) else r["response"]["output"]
        rows.append({
            "id": v.get("id"),
            "lang": v.get("language"),
            "category": v.get("category"),
            "pred": out.get("is_violation"),
            "article": out.get("article_id"),
            "top3": out.get("article_top3"),
            "p_warn": out.get("p_warn"),
            "confidence": out.get("confidence"),
        })

    rows.sort(key=lambda e: (str(e["id"])))
    for e in rows:
        print(f"- {e['id']} [{e['lang']}] {e['category']} 判定={e['pred']} 条文={e['article']} 候補={e['top3']} p_warn={e['p_warn']} confidence={e['confidence']}")


if __name__ == "__main__":
    main()

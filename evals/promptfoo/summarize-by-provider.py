"""promptfoo結果JSONを、provider（モデル）ごとに言語別集計する。

使い方（evals/promptfoo フォルダで）:
    python summarize-by-provider.py output/baseline-20261231.json

summarize.py は2モデル分を「2回分」とみなし、表は1回目だけ出す。
こちらは provider.label ごとに分けて、言語別の取りこぼし・誤検知・
再現率・適合率・条文一致を出す。
"""

import json
import sys
from collections import defaultdict


def main() -> None:
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    results = data["results"]["results"]

    # provider label -> language -> 集計
    stats = defaultdict(lambda: defaultdict(lambda: {
        "n": 0, "miss": 0, "fp": 0, "warn_true": 0, "warn_pred": 0,
        "article_ok": 0, "article_n": 0, "error": 0,
    }))

    for r in results:
        label = r["provider"]["label"]
        vars_ = r["vars"]
        lang = vars_.get("language", "?")
        expected = vars_.get("expected_is_violation") in (True, "true", "True", 1)
        out = json.loads(r["response"]["output"]) if isinstance(
            r["response"]["output"], str) else r["response"]["output"]
        s = stats[label][lang]
        s["n"] += 1
        if out.get("error"):
            s["error"] += 1
            continue
        pred = bool(out.get("is_violation"))
        if expected:
            s["warn_true"] += 1
        if pred:
            s["warn_pred"] += 1
        if expected and not pred:
            s["miss"] += 1
        if pred and not expected:
            s["fp"] += 1
        if expected and pred:
            s["article_n"] += 1
            if out.get("article_id") == vars_.get("expected_article"):
                s["article_ok"] += 1

    for label in sorted(stats):
        print(f"\n## {label}")
        print("| 言語 | 件数 | 取りこぼし | 誤検知 | 再現率 | 適合率 | 条文の一致 | 判定の失敗 |")
        print("|---|---|---|---|---|---|---|---|")
        tot = {"n": 0, "miss": 0, "fp": 0, "warn_true": 0, "warn_pred": 0,
               "article_ok": 0, "article_n": 0, "error": 0}
        for lang in sorted(stats[label]):
            s = stats[label][lang]
            for k in tot:
                tot[k] += s[k]
            recall = 1 - s["miss"] / s["warn_true"] if s["warn_true"] else 0
            prec = (s["warn_pred"] - s["fp"]) / s["warn_pred"] if s["warn_pred"] else 0
            print(f"| {lang} | {s['n']} | {s['miss']} | {s['fp']} | "
                  f"{recall:.3f} | {prec:.3f} | {s['article_ok']}/{s['article_n']} | {s['error']} |")
        recall = 1 - tot["miss"] / tot["warn_true"] if tot["warn_true"] else 0
        prec = (tot["warn_pred"] - tot["fp"]) / tot["warn_pred"] if tot["warn_pred"] else 0
        print(f"| 全体 | {tot['n']} | {tot['miss']} | {tot['fp']} | "
              f"{recall:.3f} | {prec:.3f} | {tot['article_ok']}/{tot['article_n']} | {tot['error']} |")


if __name__ == "__main__":
    main()

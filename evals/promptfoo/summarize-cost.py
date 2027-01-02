"""promptfoo結果JSONからprovider別の費用・時間を集計する。

使い方:
    python summarize-cost.py output\insult-only-20270102.json
"""

import json
import statistics
import sys
from collections import defaultdict

path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
results = data["results"]["results"]

by_provider = defaultdict(list)
for r in results:
    label = r["provider"]["label"]
    by_provider[label].append(r)

for label, rows in sorted(by_provider.items()):
    costs = []
    latencies = []
    for r in rows:
        output = r["response"]["output"]
        if isinstance(output, str):
            output = json.loads(output)
        if output.get("cost_usd") is not None:
            costs.append(output["cost_usd"])
        if output.get("latency_sec") is not None:
            latencies.append(output["latency_sec"])
    print(f"## {label} ({len(rows)}件)")
    if costs:
        print(f"- 費用合計: ${sum(costs):.4f}")
        print(f"- 1件あたり: ${sum(costs)/len(costs):.6f}")
    if latencies:
        latencies.sort()
        print(f"- 時間 中央値: {statistics.median(latencies):.2f}秒")
        print(f"- 時間 p95: {latencies[int(len(latencies)*0.95)]:.2f}秒")
        print(f"- 時間 最大: {max(latencies):.2f}秒")

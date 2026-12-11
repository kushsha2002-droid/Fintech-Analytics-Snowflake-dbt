"""Verify enabled project resources after credential-free dbt parsing."""
import json
import sys
from collections import Counter
from pathlib import Path

manifest = json.loads(Path("target/manifest.json").read_text(encoding="utf-8"))
mode = sys.argv[1]
nodes = [n for n in manifest["nodes"].values()
         if n["package_name"] == "fintech_analytics"]
counts = Counter(n["resource_type"] for n in nodes)
expected = {"model": 6, "test": 24, "seed": 2, "snapshot": 0}
if mode == "labs":
    expected.update(model=8, test=26, snapshot=1)
elif mode != "base":
    raise ValueError(mode)
for kind, count in expected.items():
    assert counts[kind] == count, (kind, counts[kind], count)
names = {n["name"]: n for n in nodes}
if mode == "labs":
    incremental = names["fct_transactions_incremental_lab"]["config"]
    assert incremental["materialized"] == "incremental"
    assert incremental["incremental_strategy"] == "merge"
    assert incremental["unique_key"] == "transaction_id"
    snapshot = names["customer_history_snapshot_lab"]["config"]
    assert snapshot["strategy"] == "check"
    assert snapshot["unique_key"] == "customer_id"
    for name in ("assert_incremental_lab_reconciliation",
                 "assert_snapshot_lab_reconciliation"):
        assert names[name]["resource_type"] == "test"
else:
    assert "fct_transactions_incremental_lab" not in names
    assert "customer_history_snapshot_lab" not in names
print(f"{mode}: validated resource counts {dict(counts)}")

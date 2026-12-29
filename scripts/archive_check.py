"""Validate transcribed Intelligence Index snapshots against local release metadata."""
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

data = Path(__file__).resolve().parents[1] / "data"
catalog = {row["releaseSlug"]: row for row in json.loads((data / "catalog.json").read_text())}
archive = json.loads((data / "archive.json").read_text())
days = defaultdict(list)
for row in archive:
    model = catalog[row["slug"]]
    assert row["name"] == model["release"], row
    assert row["companySlug"] == model["companySlug"], row
    assert row["releaseDate"] == model["date"], row
    assert date.fromisoformat(row["releaseDate"]) <= date.fromisoformat(row["published"]) <= date.fromisoformat(row["date"]), row
    assert "2025-12-28" <= row["date"] <= "2026-12-28", row
    assert 0 <= row["score"] <= 100, row
    for key in ("time", "cost"):
        if key in row:
            assert row["date"] >= "2026-06-15" and row[key] > 0, row
    for key in ("source", "scoreSource"):
        if key in row:
            source = urlparse(row[key])
            assert source.scheme == "https" and source.hostname in {"artificialanalysis.ai", "llmlearner.com"}, row
    days[row["date"]].append(row)

assert list(days) == sorted(days)
for day, rows in days.items():
    assert len(rows) >= 12
    assert len({r["version"] for r in rows}) == 1, day
    assert len({r["slug"] for r in rows}) == len(rows), day
    assert [r["rank"] for r in rows] == list(range(1, len(rows) + 1)), day
    assert all(a["score"] >= b["score"] for a, b in zip(rows, rows[1:])), day

print(f"{len(days)} snapshots, {len(archive)} rows, {len({r['slug'] for r in archive})} releases")
for metric in ("cost", "time"):
    print(metric, sum(metric in row for row in archive))

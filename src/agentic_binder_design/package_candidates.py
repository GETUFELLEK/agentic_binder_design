"""Package top candidates without exposing private data in source control."""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
from pathlib import Path


def safe_name(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.=-]+", "_", text)


def copy_if_exists(src: str | Path | None, dst: Path) -> bool:
    if not src:
        return False
    path = Path(src)
    if not path.exists() or not path.is_file():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dst)
    return True


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_rows(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def rank_rows(rows: list[dict]) -> list[dict]:
    def f(row: dict, key: str) -> float:
        try:
            return float(row.get(key, 0.0))
        except ValueError:
            return 0.0

    return sorted(rows, key=lambda r: (f(r, "iptm"), f(r, "ht_iptm"), f(r, "ranking_score")), reverse=True)


def package_rows(rows: list[dict], out_dir: Path, top_n: int) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    packaged = []
    for rank, row in enumerate(rank_rows(rows)[:top_n], 1):
        candidate = row.get("candidate") or row.get("name") or f"candidate_{rank:03d}"
        folder = out_dir / f"rank{rank:03d}_{safe_name(candidate)}"
        folder.mkdir(parents=True, exist_ok=True)
        copied = {
            "af3_json": copy_if_exists(row.get("af3_json") or row.get("json_path"), folder / "input_af3.json"),
            "model": copy_if_exists(row.get("model_cif") or row.get("pdb_path"), folder / "model.cif"),
            "summary": copy_if_exists(row.get("summary_path"), folder / "summary_confidences.json"),
            "confidence": copy_if_exists(row.get("confidences_path"), folder / "confidences.json"),
        }
        out = dict(row)
        out["rank"] = rank
        out["package_dir"] = str(folder)
        out["copied_files"] = json.dumps(copied, sort_keys=True)
        (folder / "metadata.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        packaged.append(out)
    write_rows(packaged, out_dir / "packaged_candidates.csv")
    return packaged


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics-csv", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--top-n", type=int, default=100)
    args = parser.parse_args()
    rows = read_rows(args.metrics_csv)
    packaged = package_rows(rows, args.out_dir, args.top_n)
    print(f"packaged {len(packaged)} candidates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


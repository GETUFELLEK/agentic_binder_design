"""Build a manifest for holistic AF3 rescoring.

The original internal campaign ran AF3 only on geometry-filtered designs during
the agentic loop. This utility demonstrates the safer audit pattern: collect
every unique MPNN FASTA and prepare exactly one AF3 input per unique candidate.

This public version is sanitized. It requires the target sequence to be supplied
through an environment variable rather than embedded in source control.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path


def parse_fasta(path: Path, max_score: float = 2.0) -> list[dict]:
    records: list[tuple[str, str]] = []
    header: str | None = None
    parts: list[str] = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):
            if header is not None:
                records.append((header, "".join(parts)))
            header, parts = line[1:], []
        else:
            parts.append(line)
    if header is not None:
        records.append((header, "".join(parts)))

    parsed = []
    for header, sequence in records:
        fields = {}
        for item in header.split(","):
            if "=" in item:
                key, value = item.strip().split("=", 1)
                fields[key] = value
        try:
            score = float(fields.get("score", "inf"))
        except ValueError:
            score = float("inf")
        if score > max_score:
            continue
        chains = sequence.split("/")
        if len(chains) < 3:
            continue
        parsed.append({"header": header, "score": score, "H": chains[0], "L": chains[1], "T": chains[2]})
    return sorted(parsed, key=lambda row: row["score"])


def make_af3_json(name: str, h_seq: str, l_seq: str, t_seq: str, seed: int = 42) -> dict:
    return {
        "dialect": "alphafold3",
        "version": 1,
        "name": name,
        "modelSeeds": [seed],
        "sequences": [
            {"protein": {"id": "H", "sequence": h_seq}},
            {"protein": {"id": "L", "sequence": l_seq}},
            {"protein": {"id": "T", "sequence": t_seq}},
        ],
    }


def build_manifest(fasta_root: Path, json_dir: Path, target_sequence: str) -> list[dict]:
    json_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for fasta in sorted(fasta_root.glob("**/*.fa")):
        entries = parse_fasta(fasta)
        if not entries:
            continue
        best = entries[0]
        candidate = fasta.stem
        json_path = json_dir / f"{candidate}.json"
        json_path.write_text(json.dumps(make_af3_json(candidate, best["H"], best["L"], target_sequence), indent=2) + "\n")
        rows.append({
            "candidate": candidate,
            "mpnn_score": best["score"],
            "fasta_path": str(fasta),
            "af3_json_path": str(json_path),
            "h_length": len(best["H"]),
            "l_length": len(best["L"]),
            "t_length": len(target_sequence),
        })
    return rows


def write_manifest(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fasta-root", type=Path, required=True)
    parser.add_argument("--json-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--target-sequence-env", default="TARGET_PATCH_SEQUENCE")
    args = parser.parse_args()

    target_sequence = os.environ.get(args.target_sequence_env)
    if not target_sequence:
        raise SystemExit(f"Missing target sequence environment variable: {args.target_sequence_env}")
    rows = build_manifest(args.fasta_root, args.json_dir, target_sequence)
    write_manifest(rows, args.manifest)
    print(f"wrote {len(rows)} manifest rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

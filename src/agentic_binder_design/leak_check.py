"""Simple leak checker for the sanitized public portfolio repository."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SENSITIVE_EXTENSIONS = {
    ".fa", ".fasta", ".faa", ".fastq", ".pdb", ".cif", ".mmcif", ".bcif",
    ".pkl", ".pt", ".pth", ".ckpt", ".npz", ".npy", ".csv", ".tsv", ".xlsx",
}

SENSITIVE_PATTERNS = [
    re.compile(r"\b[ACDEFGHIKLMNPQRSTVWY]{25,}\b"),
    re.compile(r"exp[ABC]__design_\d+__design_\d+"),
    re.compile(r"design_\d+__design_\d+"),
    re.compile(r"/data2?/[^\\s)]+"),
    re.compile(r"/home/[A-Za-z0-9_.-]+/Projects/[^\\s)]+"),
]

ALLOWLIST_DIRS = {".git", ".venv", "__pycache__"}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if any(part in ALLOWLIST_DIRS for part in path.parts):
            continue
        if path.is_file():
            yield path


def scan(root: Path) -> list[str]:
    findings = []
    for path in iter_files(root):
        rel = path.relative_to(root)
        if path.suffix.lower() in SENSITIVE_EXTENSIONS:
            findings.append(f"sensitive extension: {rel}")
            continue
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        for pattern in SENSITIVE_PATTERNS:
            if pattern.search(text):
                findings.append(f"pattern {pattern.pattern!r}: {rel}")
                break
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=Path("."))
    args = parser.parse_args()
    findings = scan(args.root.resolve())
    if findings:
        print("Potential leaks found:")
        for item in findings:
            print(f"  - {item}")
        return 1
    print("No obvious sequence/structure/data leaks found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

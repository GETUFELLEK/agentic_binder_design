"""Dependency-light structural triage helpers for binder candidates."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from Bio.PDB import MMCIFParser


def load_model(cif_path: Path):
    return MMCIFParser(QUIET=True).get_structure(cif_path.stem, str(cif_path))[0]


def heavy_atoms(model, chains: set[str]) -> list[dict]:
    atoms = []
    for chain in model:
        if chain.id not in chains:
            continue
        for residue in chain:
            if residue.id[0] != " ":
                continue
            for atom in residue:
                element = (atom.element or atom.name[0]).strip().upper()
                if element == "H":
                    continue
                atoms.append({
                    "chain": chain.id,
                    "resseq": int(residue.id[1]),
                    "atom": atom.name,
                    "coord": np.array(atom.coord, dtype=float),
                })
    return atoms


def contact_pairs(a_atoms: list[dict], b_atoms: list[dict], cutoff: float) -> list[tuple[dict, dict, float]]:
    if not a_atoms or not b_atoms:
        return []
    ac = np.array([a["coord"] for a in a_atoms])
    bc = np.array([b["coord"] for b in b_atoms])
    contacts = []
    cutoff2 = cutoff * cutoff
    for start in range(0, len(ac), 512):
        d2 = ((ac[start:start + 512, None, :] - bc[None, :, :]) ** 2).sum(axis=2)
        ai, bi = np.where(d2 <= cutoff2)
        for x, y in zip(ai, bi):
            contacts.append((a_atoms[start + int(x)], b_atoms[int(y)], math.sqrt(float(d2[x, y]))))
    return contacts


def triage_model(cif_path: Path, core_start: int, core_end: int, broad_start: int, broad_end: int) -> dict:
    model = load_model(cif_path)
    ab_atoms = heavy_atoms(model, {"H", "L"})
    target_atoms = heavy_atoms(model, {"T"})
    contacts = contact_pairs(ab_atoms, target_atoms, 4.5)
    clashes = contact_pairs(ab_atoms, target_atoms, 2.1)
    target_res = {b["resseq"] for _, b, _ in contacts}
    core = set(range(core_start, core_end + 1))
    broad = set(range(broad_start, broad_end + 1))
    return {
        "model_cif": str(cif_path),
        "contact_pairs_4p5": len(contacts),
        "target_contact_residues": len(target_res),
        "core_epitope_contact_residues": len(target_res & core),
        "broad_epitope_contact_residues": len(target_res & broad),
        "off_epitope_contact_residues": len(target_res - broad),
        "clash_pairs_lt2p1": len(clashes),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--models-dir", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    parser.add_argument("--core-start", type=int, default=36)
    parser.add_argument("--core-end", type=int, default=43)
    parser.add_argument("--broad-start", type=int, default=33)
    parser.add_argument("--broad-end", type=int, default=49)
    args = parser.parse_args()

    rows = [
        triage_model(path, args.core_start, args.core_end, args.broad_start, args.broad_end)
        for path in sorted(args.models_dir.glob("**/*.cif"))
    ]
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.out_csv.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["model_cif"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


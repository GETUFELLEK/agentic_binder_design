"""Batch PyRosetta InterfaceAnalyzer scoring.

PyRosetta is licensed software and is not installed by this repository. Run this
module only in an environment where PyRosetta is already available.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def score_models(models_dir: Path, out_csv: Path) -> None:
    import pyrosetta
    from pyrosetta import get_fa_scorefxn, pose_from_file
    from pyrosetta.rosetta.protocols.analysis import InterfaceAnalyzerMover

    pyrosetta.init("-mute all -ignore_unrecognized_res true")
    scorefxn = get_fa_scorefxn()
    rows = []
    for model_path in sorted(models_dir.glob("**/*.cif")):
        pose = pose_from_file(str(model_path))
        mover = InterfaceAnalyzerMover("HL_T", False, scorefxn, False, False, False)
        mover.set_pack_separated(False)
        mover.set_compute_interface_energy(True)
        mover.set_calc_dSASA(True)
        mover.apply(pose)
        rows.append({
            "model_cif": str(model_path),
            "total_score_reu": round(float(scorefxn(pose)), 3),
            "ab_t_dg_separated_reu": round(float(mover.get_interface_dG()), 3),
            "ab_t_delta_sasa": round(float(mover.get_interface_delta_sasa()), 2),
            "ab_t_num_interface_residues": int(mover.get_num_interface_residues()),
        })
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["model_cif"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--models-dir", type=Path, required=True)
    parser.add_argument("--out-csv", type=Path, required=True)
    args = parser.parse_args()
    score_models(args.models_dir, args.out_csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


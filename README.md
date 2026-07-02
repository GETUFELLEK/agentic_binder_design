# Agentic Antibody Binder Design Portfolio

This repository is a sanitized portfolio version of an internal in-silico antibody binder design campaign. It demonstrates the engineering workflow, agentic experiment orchestration, AF3-backed scoring, holistic re-analysis, and post-design triage used in a real binder design effort.

No unpublished de novo sequences, target sequences, structures, AF3 outputs, FASTAs, PDB/CIF files, or candidate identifiers are included.

## What This Shows

- Multi-cycle agentic binder design orchestration.
- Separate design arms for H3-only, L3-only, and H3+L3 loop design.
- Careful ProteinMPNN fixed-position validation to prevent off-by-one loop design errors.
- Igloo-style geometry filtering before AF3.
- Holistic AF3 re-scoring of every generated MPNN candidate to audit the filter.
- FreeSASA, epitope-contact, clash, TAP-like developability, and PyRosetta InterfaceAnalyzer triage.
- Secure packaging practices for public portfolio sharing without leaking unpublished designs.

## Repository Layout

```text
configs/
  campaign.example.yaml        Example sanitized campaign configuration
docs/
  case_study.md                Sanitized case study and results interpretation
  data_security.md             What is intentionally excluded from GitHub
src/agentic_binder_design/
  holistic_af3_manifest.py     Build a manifest for holistic AF3 re-scoring
  package_candidates.py        Package top candidates from metrics tables
  insilico_triage.py           Geometry/FreeSASA/TAP-like triage utilities
  pyrosetta_interface.py       PyRosetta InterfaceAnalyzer batch scoring
  leak_check.py                Local leak-check utility before commit/push
tests/
  test_sanitized_examples.py   Lightweight tests for public-safe examples
```

## What Is Not Included

The following are deliberately excluded:

- Real target amino-acid sequences.
- Generated binder heavy/light chain sequences.
- FASTA, PDB, CIF, AF3 JSON, AF3 confidence JSON, and packaged candidate folders.
- Exact internal candidate IDs.
- Internal filesystem paths.
- Raw metrics tables that identify unpublished candidates.

## Quick Start

Create an environment with the non-licensed dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the leak check:

```bash
python -m agentic_binder_design.leak_check .
```

Run tests:

```bash
python -m unittest discover tests
```

PyRosetta scoring requires a separately licensed PyRosetta installation. The public repository does not vendor or distribute PyRosetta.

## Portfolio Summary

The original experiment used a long antigen patch and a five-cycle agentic workflow. The campaign did not reach the desired AF3 ipTM threshold, but it exposed an important systems lesson: strict geometry filtering can miss the best AF3-scoring candidate. A holistic AF3 pass over all generated MPNN candidates was therefore added as an audit step.

The most useful engineering outcome was not only a candidate list, but a reproducible design-analysis loop:

1. Generate diverse backbones.
2. Redesign only explicitly allowed CDR residues.
3. Validate fixed-position JSONL before expensive MPNN/AF3 runs.
4. Filter on epitope-localized geometry.
5. Run AF3 on selected candidates.
6. Audit the filter with holistic AF3.
7. Triage candidates with orthogonal structure and developability metrics.

## License and Data Notice

This portfolio repository contains sanitized method code and documentation only. It is not a data release.

# Data Security and Sanitization

This repository is intended for portfolio review. It intentionally excludes unpublished design data.

## Excluded Data Classes

Do not commit:

- Target sequences.
- Designed antibody sequences.
- FASTA files.
- PDB/CIF/mmCIF structures.
- AF3 input JSONs.
- AF3 confidence JSONs.
- ProteinMPNN outputs.
- RFdiffusion outputs.
- Candidate package folders.
- Raw metrics tables with candidate IDs.
- Internal absolute paths.

## Safe to Share

Safe files include:

- Generalized pipeline code.
- Sanitized configuration templates.
- Documentation describing workflow logic.
- Aggregate statistics without sequence or exact candidate identity.
- Utility scripts for leak checking and packaging.

## Pre-Push Checklist

Run:

```bash
python -m agentic_binder_design.leak_check .
git status --short
git diff --cached --name-only
git diff --cached
```

Manually inspect staged files before pushing.

## Why This Matters

Generated binder sequences and structure predictions can represent unpublished intellectual property. A public GitHub portfolio should demonstrate engineering approach and scientific reasoning without disclosing the actual molecular designs.


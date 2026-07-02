# Sanitized Case Study: Agentic Binder Design Campaign

## Objective

The internal campaign aimed to design antibody binders against an antigen patch using an agentic, multi-cycle RFantibody/ProteinMPNN/AF3 workflow.

This public case study is sanitized. The target sequence, generated binder sequences, candidate IDs, structures, and raw metrics are not included.

## Experimental Design

Three design arms were run:

| Arm | Design Mode |
|---|---|
| ExpA | H3-only design |
| ExpB | L3-only design |
| ExpC | H3+L3 combined design |

Each arm used iterative cycles:

1. Generate or refine antibody-antigen backbones.
2. Redesign only the intended CDR positions.
3. Validate fixed-position JSONL before ProteinMPNN.
4. Filter generated candidates using epitope-localized geometry.
5. Run AF3 on selected candidates.
6. Select seeds for the next cycle.

## Critical Engineering Control

The most important pre-flight check was verifying exactly which residues ProteinMPNN was allowed to redesign.

For example, an H3-only design arm should free only H3 residues and fix:

- All heavy-chain residues outside H3.
- All light-chain residues.
- All antigen residues.

This check prevents expensive compute from being spent on incorrectly constrained designs.

## Holistic AF3 Audit

The original agentic loop used a geometry filter before AF3. To test whether that filter was too strict, a holistic AF3 audit was added:

```text
Run AF3 once for every unique MPNN candidate, not only igloo-filtered candidates.
```

This audit showed that the filter could miss candidates that scored better by AF3, even though the overall campaign still did not reach the target AF3 confidence threshold.

## In-Silico Triage

The top candidates were re-analyzed with:

- AF3 confidence metrics.
- FreeSASA buried surface area.
- Epitope-localized contacts.
- Clash counts.
- CDR-to-epitope distances.
- TAP-like sequence developability flags.
- PyRosetta InterfaceAnalyzer energy metrics.

## Lessons Learned

1. Agentic loops need careful state tracking. Missing seed provenance can make later cycles hard to interpret.
2. Fixed-position files are high-risk inputs and should be validated before every MPNN run.
3. Geometry filters should reward contacts to the intended epitope, not arbitrary contacts on a long target patch.
4. Holistic AF3 rescoring is a useful audit for selection bias.
5. Orthogonal triage matters because AF3 confidence, interface BSA, and Rosetta interface energy may rank candidates differently.

## Public Result Summary

The campaign produced multiple physically contacting candidates, but the top candidates did not reach the desired AF3 confidence threshold. The strongest portfolio-relevant result is the pipeline itself: a reproducible agentic design-analysis loop with explicit quality controls and post-hoc filter auditing.


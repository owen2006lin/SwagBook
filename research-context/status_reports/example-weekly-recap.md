---
week: 2026-W01
date: 2026-01-04
phase: exploration
status: at-risk
confidence: medium
---

# Weekly Status Report — Week 01 (2026-01-04) *(Example)*

> **Note:** This is a fictional example showing how to fill out [`weekly-recap-template.md`](weekly-recap-template.md) with concrete, honest entries. Delete or replace it when starting your project.

## Snapshot

- **One-line summary:** Baseline pipeline is reproducible, naive frequency-weighting failed on out-of-distribution splits, and a surprising failure mode pointed to a cleaner formulation.
- **Biggest win:** Isolated why the baseline degrades on long inputs (tail truncation + calibration drift), giving us a testable mechanism.
- **Biggest risk / blocker:** Two recent 2025 papers address a closely related calibration failure; need to verify our angle is genuinely distinct.
- **Key decision made:** Dropped the heuristic re-weighting variant early instead of tuning hyperparameters further.

---

## 1. Results

### Completed Work & Metrics

| Experiment / Task | Goal | Outcome / Key Numbers | Verdict | Links / Artifacts |
| --- | --- | --- | --- | --- |
| Baseline reproduction | Match published numbers on Bench-A | 74.2% acc (paper: 74.5%), 3 seeds | Pass | `runs/w01-baseline` |
| Heuristic frequency weighting | Improve OOD tail accuracy | 74.0% ID (-0.2%), 51.1% OOD (-1.8%) | Fail | `runs/w01-freq-weight` |
| Error bucket breakdown | Diagnose OOD drop | 68% of errors occur when context > 2k tokens | Pass | `notebooks/w01-error-audit` |

### What Worked
- Reproducible 3-seed baseline established in under 20 minutes per run; evaluation harness now logs ID and OOD slices separately.
- Stratified error audit cleanly separated length-driven failures from domain-shift failures.

### What Failed or Was Ruled Out
- Static frequency re-weighting hurt OOD accuracy across all 4 tested temperatures; ruling this approach out.

### In Progress / Deferred
- Controlled synthetic length-stress benchmark (80% built; waiting on tokenizer edge-case fix).

---

## 2. Discovery

- **Core insight:** OOD degradation is not primarily caused by rare classes — it is driven by attention/logit calibration drifting monotonically with sequence length.
- **Surprises & anomalies:** Even easy, high-frequency examples fail once placed after 2k distractor tokens, whereas rare classes in short contexts remain accurate.
- **Mechanism / explanation:** Unnormalized score accumulation appears to saturate the decision boundary on longer sequences (hypothesis — verified correlation, causal intervention still pending).
- **Assumptions updated:**
  - *Previously assumed:* Class imbalance under shift was the main bottleneck.
  - *Now believe:* Length-dependent score drift dominates; fixing calibration per length bucket should recover most of the OOD gap.

---

## 3. Novelty Check

- **Literature / prior art checked this week:** Reviewed *Smith et al. (2025)* on post-hoc temperature scaling for long contexts and *Chen et al. (2025)* on length-invariant pooling.
- **What is genuinely new right now:** Pinpointing *when* drift triggers at inference time without needing length-specific validation data (still needs proof that this beats simple temperature scaling).
- **Closest overlap / competing work:** *Smith et al. (2025)* also observe length-driven miscalibration, though they require held-out long-context calibration sets.
- **Skeptical reviewer probe:**
  - *Likely objection ("Isn't this just post-hoc temperature scaling from Smith et al.?"):*
  - *Current answer:* Not yet proven — we must benchmark directly against *Smith et al.* under zero-shot length extrapolation next week.
- **Novelty verdict:** `needs differentiation`

---

## 4. Story

- **Working thesis (1–2 sentences):** Standard OOD failures on long-input benchmarks are largely a length-calibration artifact rather than a representation failure, and a training-free normalization rule can recover OOD accuracy without long-context validation data.
- **How the story changed this week:** Shifted from "fixing rare-class OOD generalization" to "diagnosing and eliminating length-driven calibration drift."
- **What is solid in the narrative:** The error decomposition showing 68% of OOD failures correlate with length rather than class rarity.
- **Single weakest link:** We have not yet shown a causal fix that outperforms *Smith et al. (2025)* on zero-shot length extrapolation.

---

## 5. Next Week

### Top Priorities (max 3)
1. **Priority 1:** Run causal intervention (length-adaptive normalization) and compare directly against *Smith et al. (2025)*.
   - *Success criterion:* Recover at least +5% OOD accuracy over baseline and outperform *Smith et al.* when no long-context calibration set is available.
2. **Priority 2:** Finish synthetic length-stress test to isolate score saturation cleanly.
   - *Success criterion:* Clear monotonic drift curve reproduced on synthetic data and flattened by the intervention.
3. **Priority 3:** Check 3–5 more recent papers on length extrapolation / inference-time calibration to close the novelty check.
   - *Success criterion:* Short comparison table confirming our exact differentiator (or flagging a needed pivot).

### Open Questions & Decisions Needed
- If *Smith et al.* already solves 90% of the gap with minimal calibration data, do we pivot to a purely diagnostic/analysis paper or look for a setting where calibration sets are unavailable?

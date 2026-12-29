# Veri-Fly Two-Layer Self-Audit Checklist (Papers & Code)

Use this checklist **before relying on a paper** or **before submitting your own manuscript**. Every item is derived from recurring failure modes observed across 138 connectome papers and 84 auditable codebases.

---

## Layer 1 · Paper, Figures & Supplement Self-Consistency

### A. Claims vs. Own Results
- [ ] **No Abstract–Figure Contradiction**: Every claim of generality in the Title/Abstract (*"necessary & sufficient"*, *"across all datasets/legs"*) holds in the main figures, extended data, and supplementary tables.
- [ ] **Consistent Denominators & Accuracies**: Summary percentages in the main text match raw counts in supplementary tables without cherry-picking a single operating point.
- [ ] **Explicit Model Scope**: If a simplified/toy model is used to illustrate intuition, its assumptions are clearly framed as conceptual rather than quantitative proof.

### B. Selection, Parameters & Baselines
- [ ] **No Silent Cross-Figure Parameter Shifts**: Key ratios, thresholds, and stimulus frequencies remain consistent across main and extended figures — or every change is disclosed explicitly in the caption/Methods.
- [ ] **Zero Train/Test Leakage**: Train/validation/test splits occur strictly at the biological-subject (animal) level *before* any augmentation, combinatorial pairing, or feature selection.
- [ ] **Fair Capacity-Matched Baselines**: Claims that real connectome/biological structure drives performance are tested against degree-/capacity-matched random graphs and without hidden external trainable readouts (MLP/GRU) masking null performance.
- [ ] **Disclosed Exclusions**: All excluded animals, trials, genetic lines, or non-converging simulation runs are reported with pre-specified criteria.

### C. Experimental & Biological Boundaries
- [ ] **Closed-Loop vs. Open-Loop Alignment**: Behavioral validations preserve or match the sensory-feedback condition assumed by the computational model.
- [ ] **Transparent Wet-Lab Limits**: Where genetic/physiological tools prevent direct causal manipulation of target cells, claims are accurately hedged (*"putative"*, *"candidate"*) in Title, Abstract, and Discussion alike.

---

## Layer 2 · Top 6 Silent Source-Code Traps (Read-Only Check)

Across 84 core codebases, **unintentional silent bugs outnumber hidden tweaks 3.0× (226 vs. 75)**. Check these 6 high-frequency failure points before release:

1. **Graph Construction & Edge Aggregation**
   - [ ] Multi-region or multi-synapse edge tables are explicitly summed (`groupby(...).sum()`) *before* building `nx.DiGraph` / `nx.Graph` (preventing silent edge overwrites).
   - [ ] Directed vs. undirected degree comparisons match the exact degree definition (`out_degree` vs. `in + out`).
2. **Null-Model Rewiring Invariants**
   - [ ] Random rewiring permutes pre- and post-synaptic endpoints **independently** (never applying the same permutation to both, which merely relabels nodes with 0 rewired edges).
   - [ ] Add a unit assertion verifying edge overlap `< 100%` and preserved degree/weight invariants.
3. **Statistical Test & Error-Bar Correctness**
   - [ ] Explicitly pass `alternative='two-sided'` (avoiding legacy `scipy < 1.7` one-sided defaults in `mannwhitneyu`).
   - [ ] Paired experiments call paired tests (`wilcoxon`, `ttest_rel`), not unpaired tests (`mannwhitneyu`, `ttest_ind`).
   - [ ] SEM and 95% CI divide by $\sqrt{n}$, never by $n$; sample size $N$ matches independent animals rather than pooled trials/frames/ROIs.
4. **Array Broadcasting, Indexing & Loop State**
   - [ ] Verify tensor shapes before `np.tile` / `np.sum` / broadcasting (avoiding accidental $1000\times$ summation or silent index overwrites).
   - [ ] Reset accumulators inside inner loops (especially in Cython/Numba/MATLAB motif counters) and include symmetry multiplicity factors ($2\times, 3\times$) in null expectations.
5. **Signal Processing & Baseline Formulas**
   - [ ] Verify filter cutoff normalization (e.g., MATLAB `butter(n, fc / (fs / 2))` includes the Nyquist factor `1/2`).
   - [ ] Double-check $\Delta F / F_0 = (F - F_0) / F_0$ denominators (not instantaneous $F$).
6. **Simulation Integrity & Hidden Degrees of Freedom**
   - [ ] Stimulation hooks do not silently zero out refractory periods (`rfc = 0`) or inject undocumented supraphysiological voltage steps.
   - [ ] Freeze and log active parameters (e.g., assert `named_parameters()`) so published scripts reproduce main figures without undisclosed overrides.

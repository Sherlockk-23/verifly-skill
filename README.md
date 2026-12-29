# Veri-Fly Skill

**An AI-assisted scientific evidence check-up for papers & codebases in AI × Biology** — distilled from auditing **138 *Drosophila* connectome papers** (36 *Nature*, 20 *Cell/Neuron/Nat. Neurosci.*, 41 other peer-reviewed journals, 41 preprints) and **84 auditable core codebases**.

> **Single Principle:** *Can the paper's own analysis and code genuinely support its claimed conclusions?*

---

## Why Veri-Fly?

Our large-scale audit of 138 connectome papers uncovered three key empirical lessons:
1. **81.3% of substantive code flaws are invisible from the paper and supplement alone** — reading the PDF is not enough.
2. **Silent operator/stats bugs outnumber hidden tweaks by 3.0× (226 vs. 75)** — untested scientific scripts interact with publication survivorship bias (bugs that flatter main figures survive peer review).
3. **Different review systems impose biased positive constraints** — peer-reviewed journals strongly enforce baseline controls and code release, yet rarely inspect code; code-native preprints release less code overall, yet their released codebases are ~10× cleaner when audited strictly.

At the same time, **raw AI auditors are overly picky**: they flag reasonable conceptual models and physically infeasible wet-lab controls alongside real bugs. **Veri-Fly** pairs read-only text/appendix/code verification with **de-inflation & contextual stratification** so you surface real flaws without throwing away genuine scientific contributions.

---

## What's Inside

```text
verifly-skill/
├── SKILL.md                          # Agent Skill definition (Claude Code / Codex / Antigravity)
├── checklists/
│   └── verifly_checklist.md          # Practical two-layer paper + 6-trap code self-audit checklist
├── scripts/
│   └── verify_code_citations.py      # Zero-execution notebook dumper + line/SHA-256 citation verifier
├── LICENSE                           # MIT License
└── README.md
```

---

## Quick Start

### 1. Install as an AI Agent Skill
Copy this folder into your agent's skills directory:
- **Claude Code**: `~/.claude/skills/verifly-audit/` (or `.claude/skills/verifly-audit/` in a repo)
- **Antigravity / Gemini CLI**: `~/.gemini/config/skills/verifly-audit/`
- **Codex / Custom Agents**: Point your system prompt or tool instructions to `SKILL.md` and `checklists/verifly_checklist.md`.

Then prompt your agent:
```text
Use the verifly-audit skill to audit ./paper.pdf (and ./supp/, ./code_repo/).
Separate unambiguous hard/code bugs from contextual modeling or wet-lab limits.
```

### 2. Use the Standalone Read-Only Code Verifier
Zero external dependencies (Python 3.8+ standard library only) and **zero execution of target code**:

```bash
# 1) Export Jupyter notebooks to line-numbered .cells.py mirrors (read-only)
python scripts/verify_code_citations.py --dump-notebooks path/to/repo

# 2) Verify all cited file paths, 1-based line ranges, snippets, and SHA-256 hashes
python scripts/verify_code_citations.py --repo path/to/repo --findings findings.json
```

---

## Acknowledgements

- Built for *Computational Neuroscience: Data & Methods* (Tsinghua University), guided by **Prof. Lu Mi** and **Dr. Haoxuan Li**.
- Inspired by and grateful to open scientific verification efforts including [`DEAlden/ai-gengtongxue`](https://github.com/DEAlden/ai-gengtongxue), [`PolarisFTL/paper-code-audit`](https://github.com/PolarisFTL/paper-code-audit), ETH SRI ICLR 2027 Irregularities, Red-Flag Research, and Blacklight.

## License

MIT License. See [LICENSE](LICENSE).

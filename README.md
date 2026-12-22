# Management Academic Polish
**Bilingual academic editing for management research and humanities/social-science grant proposals, with evidence preservation.**

面向中英文学术写作的管理学专用 Agent Skill，重点服务战略与创新管理、组织与人力资源管理、管理学实证研究、案例研究，以及各学科人文社会科学研究项目申请书（含国家社科基金、教育部人文社科等）。

Unlike general-purpose text rewriters, Management Academic Polish is designed around the conventions of management scholarship: theoretical mechanisms, construct precision, empirical identification, case evidence, and defensible theoretical and practical contributions. It helps authors improve clarity, coherence, and voice without silently changing results, references, constructs, or the strength of claims. It does not infer authorship, guarantee detector scores, or replace journal-specific AI-use disclosure.

## 0.2.2

Review which claim each result supports, which task each method covers, and what each qualifier modifies. Preserve the distinction between questions, measurement choices and results. Keep private drafts and reports outside the repository. Use synthetic tests only.

## Features / 功能

- **Bilingual routing**: shared management-research standards in English and Chinese, with dedicated guidance for Chinese management papers and humanities/social-science grant applications.
- **Section-aware editing**: introduction, hypotheses, empirical methods/results, case studies, discussion, and grant proposals.
- **Journal-derived writing patterns**: close reading of management/economics papers, with section-specific checks and contextual exceptions, rather than a blacklist. See [journal examples](references/journal-patterns.md).
- **Claim–evidence review**: independently annotate each key claim and compare model attribution, direction, certainty, evidence and status; the [claim checker](scripts/review_claims.py) reports annotation differences and missing anchors, not semantic truth.
- **Conservative fact gate**: read-only before/after comparison of protected numbers, statistical expressions, citations, labels, policy/project IDs, formula text and user-specified terms; paragraph-level checking.
- **Offline**: the validation script runs with Python 3's standard library. No network requests or credentials.
- **Evidence boundaries**: statistical significance does not imply a difference between coefficients; association does not establish causation. Report ambiguities separately instead of silently rewriting conclusions.

## Install

Clone into a directory your agent discovers as a skill, e.g. for Codex:

```bash
git clone https://github.com/ShellLayer/management-academic-polish.git ~/.agents/skills/management-academic-polish
```

For Claude Code, clone to `~/.claude/skills/management-academic-polish`. Restart or open a fresh session if skill discovery needs refreshing.

Invoke by name: `$management-academic-polish` (Codex), or ask your agent to use Management Academic Polish.

Example prompt:

> 润色下列中文管理学论文结果部分。保留变量含义、样本、系数、显著性和引用，不新增研究结论；如果发现证据或论证问题，单列说明。

## Validate a rewrite

Preserve the original as a separate copy. Run from this repository:

```bash
python scripts/academic_fact_gate.py before.md after.md --term "探索性创新" --term "利用式创新"
python scripts/academic_fact_gate.py before.docx after.docx
python -B -m unittest discover -s tests -v
```

Exit 0 means no difference or cue was detected. Exit 1 indicates a difference or review cue. Exit 2 indicates an input/read error. Inspect `literal_match`, missing and added items, and `review_flags` separately. The latter includes paragraph numbers and heuristic rule names for ordered lists, model or group attribution, source roles, method scope and other cues, mainly in Chinese. Rephrasing may trigger a cue. A cue requests review. Some simple counts and approximate quantities are normalized, while explicit `--term` arguments always use exact counts. A passing gate does **not** validate evidence, statistical identification, or the meaning or assignment of values inside a paragraph. For DOCX, the check reads main-document paragraphs and table text; formulas stored as objects, fields, footnotes, tracked changes, layout and attachments require separate inspection.

For high-risk revisions, [claim review](references/claim-review.md) compares independently prepared, source-anchored annotations:

```bash
python scripts/review_claims.py before.md after.md before_claims.json after_claims.json
```
The test suite includes literal fact changes plus claim-ledger cases (e.g., coefficients swapped within a paragraph, planned activities rewritten as completed, and permitted paragraph reordering). See [comparative design audit](references/design-references.md) for sources and evaluation limits. A matching annotation is not verification of truth or completeness.

## Structure

- `SKILL.md`: management-specific entry point and English/Chinese routing
- `references/chinese-management.md`: Chinese management research and NSSF guidance
- `references/journal-patterns.md`: journal-based Chinese argumentative and stylistic guidance
- `references/claim-review.md`: claim ledger workflow and schema
- `references/design-references.md`: open-source projects, design choices and evaluation plan
- `scripts/review_claims.py`: annotation comparison and optional ordered-value binding checks
- `scripts/review_signals.py`: local cues shared by both checkers
- `scripts/academic_fact_gate.py`: reproducible read-only validation
- `tests/`: synthetic regression tests
- `LICENSE`: upstream MIT license and attribution

## Acknowledgments

This project adapts [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer), v0.3.3 (MIT). The original copyright and license are retained. Its upstream credits include [blader/humanizer](https://github.com/blader/humanizer) and [koaeraser/ARMS](https://github.com/koaeraser/ARMS). Additional design references: [junbolian/Academic-Humanizer](https://github.com/junbolian/Academic-Humanizer), [IA20201/academic-polish-skill](https://github.com/IA20201/academic-polish-skill), [DawnJson/zh-paper-polish](https://github.com/DawnJson/zh-paper-polish), and [xiaofenggan01/aigc-reduce](https://github.com/xiaofenggan01/aigc-reduce). The Chinese management reference and local comparison script are original adaptations inspired by these design ideas, not copies of their code.

Licensed under MIT; see LICENSE. Always follow your target venue's disclosure and research integrity requirements.

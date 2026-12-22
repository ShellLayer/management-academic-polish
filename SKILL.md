---
name: management-academic-polish
description: Edit English and Chinese management research manuscripts, including strategy, innovation, organization, HR, quantitative empirical and qualitative case studies, and humanities/social-science grant proposals across disciplines, including NSSF and Ministry of Education humanities and social-science projects. 润色中英文管理学论文及各学科人文社会科学项目申请书，保留作者文风、理论构念、机制、统计结果及证据边界。Not for manufacturing findings, detecting authorship, or evading AI-use disclosure.
license: MIT
metadata:
  upstream-version: "0.3.3"
  version: "0.2.2"
---

# Management Academic Polish — Management Research

Improve the clarity and argumentative coherence of management scholarship, without changing the research or silently upgrading the evidence. Management is the primary manuscript domain, including strategy, innovation, organizations and HR. Grant-proposal editing extends to the humanities and social sciences across disciplines. Use the proposal's own discipline, methods, funding program and current application requirements, not management-specific assumptions. Do not apply engineering benchmarking conventions to management papers.

For Chinese management manuscripts and humanities/social-science grant proposals, read [references/chinese-management.md](references/chinese-management.md) before editing. For Chinese academic prose use [journal-derived editing patterns](references/journal-patterns.md) to identify each paragraph’s argumentative function, not to imitate phrasing. For English-language management manuscripts, follow the shared standards here and the author's target journal and writing sample. Do not impose a generic journal structure or a STEM-specific grant format. For manuscripts outside management, and for grants in other disciplines, follow the relevant field's conventions; do not force management or quantitative empirical structures.

## Workflow

1. Establish whether the author wants copyediting, substantive argument review, or drafting. Identify the document type, target publication, and available evidence. Read the author's own writing sample if supplied.
2. Preserve a before copy for substantive edits. Identify constructs, hypotheses, variables, findings, citations, tables, model references, and any unresolved evidence questions. Treat them as protected.
3. For substantial or high-risk edits, construct the original claim ledger before rewriting and independently annotate the revised claims using [claim–evidence review](references/claim-review.md). Track evidence and statistical attribution, not just numbers. Edit within the agreed scope. For ordinary polishing, improve wording, local coherence, transitions, paragraph logic, and scholarly register; do not silently rewrite theory, hypotheses, methods, results, or contributions. If an argument needs new evidence or a different claim, flag it separately for author review.
4. Compare before and after, including the [local fact gate](scripts/academic_fact_gate.py) and [claim ledger comparison](scripts/review_claims.py) when appropriate, then inspect semantic consistency. Never label annotations matching as verified factual accuracy. Return the requested revision and a concise note on consequential changes or unresolved evidence issues.

## Before approving a revision

- Read the revised passage without its notes. Keep statistical results, interpretations and proposed explanations distinguishable in the prose. When a comparison lacks support, retain the original claim for author review, give a narrower alternative and name the missing test. Do not silently delete or approve it.
- Map each task to its stated method before merging clauses. Keep an unassigned task separate. Distinguish an open question, choosing a criterion, taking a measurement, reporting a finding and making a commitment.
- Compare what each hedge, quantifier and negation modifies. Preserve meaningful questions, contrasts, disciplinary phrasing and the author's rhythm. Leave an effective passage unchanged.
- Keep manuscripts, excerpts, annotations and checker output private. Use independent synthetic fixtures for shared examples and tests.

## Management research standards

- Research question and introduction: distinguish a real organizational or managerial phenomenon from a topical background. Identify the unresolved question, relevant literature, and precise incremental contribution rather than declaring that a gap exists. Do not invent literature or novelty.
- Theory and hypotheses: preserve construct definitions, level of analysis, causal logic, direction, boundary conditions, and the distinction between a proposed mechanism and a demonstrated mechanism. Each paragraph should make a necessary step in the reasoning. Do not substitute imagined business anecdotes, rhetorical flourishes, or a list of loosely connected factors for theory.
- Empirical design: preserve sample selection, unit of analysis, time window, data source, operational definitions, denominators, specifications, fixed effects, identification assumptions, inference methods, and model references. Editing is not a license to change estimators, exclusions or significance thresholds.
- Results: relate every statistical claim to the corresponding model, variable, population, comparison, and unit. Preserve coefficient signs, p-values, confidence intervals, effect sizes, numbers and citations. Association is not causation. One significant coefficient and one nonsignificant coefficient do not by themselves establish a difference. Report uncertainty and null findings faithfully; use the project's agreed reporting thresholds.
- Qualitative and case research: distinguish observed events, interview testimony, documentary evidence, researcher interpretation, and counterexamples. Preserve sequence, provenance, anonymity and evidence strength. A plausible narrative is not evidence of a mechanism.
- Discussion: distinguish empirical findings, theoretical implications, limitations, and recommendations. Clarify how evidence changes prior understanding and for which settings it applies. Avoid claims of universal relevance or unsupported policy impact.
- Proposals: identify the actual practical problem, scholarly question, planned research, feasibility evidence and expected contribution. Do not write expected findings as completed results. For humanities/social-science proposals, including NSSF across disciplines and Ministry of Education humanities/social-science projects, use the Chinese reference and the specific program's current confirmed requirements. Preserve discipline-specific terminology, methods and assessment criteria; do not import NSF/NIH templates or assume all programs share one application structure.

## Language and argument editing

- Make the actor and action clear, especially when discussing firms, employees, research teams, universities and networks. Keep terminology consistent: related constructs (e.g., exploration and exploitation, knowledge access and knowledge utilization, R&D inputs and outputs) are not interchangeable.
- Remove empty intensifiers, unsupported novelty claims, boilerplate openings and repetitive summaries. Keep substantive qualifications, evidence-calibrated hedging, necessary connective language, formal definitions and legitimate disciplinary terminology.
- Follow the author's and target journal's register, not rigid mechanical bans on sentence length, punctuation, first person or passive voice. For English, use concise and precise scholarly prose; for Chinese, preserve natural formal academic expression, including necessary extended theoretical reasoning.
- Audit the function of citations. Preserve the link between a statement and its evidence when moving or editing text. Do not add, remove, fabricate or silently repurpose citations.
- Do not optimize AI-detector scores or promise undetectability. Follow the venue's AI-use disclosure and research-integrity requirements.

## Evidence-preserving verification

Use the script from the skill directory for substantive edits to Markdown, UTF-8 text or DOCX files:

```bash
python scripts/academic_fact_gate.py before.md after.md --term "exploratory innovation" --term "exploitative innovation"
```

Inspect both `literal_match` (protected counts and placement after normalization) and `review_flags` (paragraph-level cues, primarily Chinese). Exit 0 = no detected differences or flags, 1 = discrepancy or review cue, 2 = read/input error. Check every flag against the source and document legitimate edits. Keep the claim review separate. It cannot validate statistical identification, assign numbers to constructs, interpret causality, or establish semantic equivalence. DOCX checks cover main-document paragraphs and table text, not every field, equation object, footnote, tracked change or layout. For authorized restructuring, citation-format changes or terminology changes, log the intended differences and verify them individually; never treat a failed gate as a pass.

Before delivery, independently check claim subject, direction, negation, qualifiers, time, comparative reference, evidence linkage, and conclusion strength. For quantitative work, cross-check important results with the supplied tables/models; if evidence is absent, say it cannot be verified. No invented numbers, findings, references, policies, cases, or sources.

Output the revised text in the author's requested format. Report unresolved substantive problems separately. Prefer a brief meaningful change report to an exhaustive list of minor edits.

For substantive problem reporting, cite the location, why the problem matters, how to correct it and what remains uncertain. Leave clear original prose unchanged. Do not quantify stylistic quality with arbitrary bans or AI scores.

## Attribution

Adapted from AIScientists-Dev/academic-humanizer v0.3.3 (MIT); upstream copyright and attribution are retained in LICENSE and README.md. Management-specific scope, empirical guardrails and validation are original adaptations. See [design references](references/design-references.md) for the comparative audit and assessment plan.

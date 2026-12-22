# Claim–evidence review / 论断与证据复核

For substantive management manuscript edits, the public fact gate compares literal quantities and references, not their meaning. A second independent claim review is required when a paragraph contains multiple models, outcomes, competing mechanisms, source attributions, or policy/case stages.

## Procedure

1. Freeze the original. Extract each material proposition from the original separately. Give each a stable claim ID. Split model-specific findings, comparative statements, different outcomes, theoretical propositions, and policy recommendations into individual claims.
2. Annotate actor, relation, outcome, scope, direction, certainty, stage, evidence and statistics. Use consistent canonical labels and exact numerical strings (sign, unit, model and statistic name), referencing the original table/model or source. Never infer missing values. Use `unknown` when unresolved, and `not_applicable` only where irrelevant.
3. Edit the prose. Independently annotate the revised text; do not copy the before ledger and assume it is still true. Use literal snippets uniquely locating each claim in the corresponding paragraph. Preserve IDs but not paragraph numbers if the author approved restructuring.
4. Compare independently annotated ledgers with the script; inspect changes and unresolved rows. Confirm missing/new claims as intended or correct the rewrite. Then verify the annotations against both texts AND available source evidence; a matching ledger is not a semantic or factual guarantee.

## Minimal schema (synthetic example, not a reported research result)

```json
[
  {
    "id": "result.model1.ai",
    "paragraph": 3,
    "quote": "模型1中AI与创新正相关，系数0.21，p=0.08",
    "actor": "AI application",
    "relation": "association",
    "outcome": "innovation",
    "scope": "listed manufacturing firms",
    "direction": "positive",
    "certainty": "positive, significant at project-defined 10% threshold",
    "stage": "observed",
    "evidence": "Table 2 model 1",
    "statistics": {"coefficient": "0.21", "p": "0.08"}
  }
]
```

The paragraph number uses the same document extraction as the original fact gate: blank-line separated nonempty text blocks or nonempty DOCX main-body paragraphs, including table paragraphs. `quote` must be a literal span in that paragraph. Allowed stage labels: observed, inferred, hypothesized, planned, recommended, reported, not_applicable, unknown. Keep arbitrary canonical strings stable across ledgers rather than changing spelling to match rewritten prose. Omit no required field; use an empty statistics object only when no statistic is relevant.

```bash
python scripts/review_claims.py before.md after.md before_claims.json after_claims.json
```

- `ANNOTATIONS_MATCH` (0): supplied fields and anchors match with no detected review cues. Not proof that either annotation is correct or complete.
- `ANNOTATION_DELTA` (1): compared claim IDs or field values differ; verify intentional or correct the edit.
- `REVIEW_REQUIRED` (3): unresolved annotations, ambiguous or missing anchors, empty ledgers or review cues. Do not treat this as a pass.
- `INPUT_ERROR` (2): invalid input. Correct input before using results.

When one claim is divided into two, or a substantive claim is corrected with author approval, document the mapping/authorized change and verify it individually. The original fact check remains in force.

## Attribution and scope checks

- For each supported statistic, identify the sample, variable, table, model, column, comparison and unit in the ledger. Include the numeric string in its quote. A changed order can shift attribution without changing the set of values.
- For a single Chinese ordered list with a marker such as `分别为`, use an optional `binding` on each row. For the invented sentence “表6中K和R分别为7、9”, the row for K can set `"statistics": {"n": "7"}` and `"binding": {"source": "表6", "variable": "K", "statistic": "n", "position": 1}`. Use a one-based value position. Quote the complete list. Use a literal source label from that paragraph. Put finer column and model detail in `evidence`. If a label is unavailable, record unresolved evidence and inspect the source separately.
- Reconstruct bindings from each text independently. The script checks label presence and the value at the supplied position. It cannot infer the correct variable position or verify the source table. Verify the mapping by reading the original evidence. A missing numeric anchor, ambiguous binding or changed review cue requires review even if field values match.
- Use optional canonical strings `method` and `task` to record which method covers which task. Use `speech_act` for question, criterion, measurement, result or recommendation, `qualifies` for the exact proposition affected by a hedge and `source_role` for the speaker. Compare each applicable field on both sides. Keep a distinct row for each differently scoped action.
- Inspect all returned issues even when the primary status is ANNOTATION_DELTA. A flag can reflect an acceptable edit. Resolve by direct review and preserve the record locally.

## Reporting

For each high-risk finding, state its location, what changed, whether it is intended, how it was verified, and unresolved questions. Keep statuses separate: literal facts; independently annotated claims; evidence/source verification; author approval. Do not report a single “quality score” that hides evidence gaps. For clear unchanged sentences, no modification is the best edit.

# Controlled diagnosis and bounded experiments

## Decision

Use the corrected CATAN router on the evaluation branch. Keep the original five-sentence index, dense ranking, three passages and 0.35 threshold as the comparison configuration. Test five passages in generation before changing that default. The archived and CPU results below are available. GPU answer outcomes and independent human grades are pending.

## Retrieval experiment

All settings used the same pinned Space index, MiniLM encoder, game filter and 88 development questions expecting an answer with prelisted evidence. The public index has 118 CATAN and 44 Monopoly passages. This reconstruction bypasses routing. The gold list is non-exhaustive and can cover multiple parts of a rule. Recall measures listed rows retrieved, averaged per question. MRR is mean reciprocal rank of the first listed row, counting misses as zero. The lexical experiment fused dense rank and within-game BM25 rank with reciprocal-rank fusion (constant 60) after applying the dense threshold. There was no model generation.

| Ranking | k | Floor | Listed hit | Mean recall | MRR | Empty | Paired hit gains / losses vs original |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dense | 1 | .35 | 22/88 | .169 | .250 | 0 | 0 / 31 |
| Dense | 3 | .25 | 53/88 | .471 | .400 | 0 | 0 / 0 |
| Dense, original | 3 | .35 | 53/88 | .471 | .400 | 0 | 0 / 0 |
| Dense | 3 | .45 | 47/88 | .404 | .367 | 7 | 0 / 6 |
| Dense | 5 | .35 | 66/88 | .625 | .434 | 0 | 13 / 0 |
| Dense + BM25 | 3 | .35 | 55/88 | .512 | .422 | 0 | 5 / 3 |

At five passages, a superset of the original three, listed-row hit improves by 14.8 percentage points. Some gains find truly additional rules: Q047 retrieves the bank's four-for-one exchange; Q082 retrieves the standard hotel prerequisite after a short-game passage ranked first. Q006 and Q013 already have sufficient alternative passages at three. Additional context could confuse the generator, particularly where standard and short-game material occur together. Raising the threshold lost six hits and created seven empty sets. The fusion experiment has three paired regressions and is not selected.

To reproduce, use the CPU dependencies and pinned assets in the evaluation README. From this directory run:

```sh
python -B retrieval_sweep.py --encoder model.onnx --tokenizer tokenizer.json --index index_5.json --output retrieval_sweep.json
python -B -m unittest -v
```

## Four-case diagnosis

| ID | Historical RAG5 final text signature | Reconstructed top-three rows, scores | Diagnosis and verified-evidence control |
|---|---|---|---|
| Q001 | Insufficient evidence | 78 .494, 28 .491, 27 .489 | Retrieved robber rules omit the resource-shortage exception even at five. Supply rows 74 and 70 to test applying both rules. |
| Q003 | Insufficient evidence | 36 .556, 37 .529, 25 .510 | Rows 36 and 25 establish that a city doubles the adjacent hex yield. Supply rows 25 and 36. The archived refusal alone cannot establish that the historical generator received this evidence. |
| Q006 | Insufficient evidence | 51 .661, 27 .632, 74 .587 | Row 51 permits choosing an eligible adjacent victim. It is sufficient despite a listed-row miss at three. Supply 51 and 78. This confirms an evaluation-label limitation. |
| Q010 | Switch to Monopoly | 59 .497, 37 .473, 66 .472 after bypass | Original routing returns before retrieval. Row 66 supplies the card effect. Dense context lacks the complete play restrictions. Supply 98, 29 and 66. The experimental lexical fusion ranks 66 first and retrieves 41 and 44. |

The new router excludes the phrase “Monopoly development card(s)” from literal game-name detection when CATAN is selected. It preserves the question text presented to retrieval and generation. Comparing both routers across 97 development inputs changed only Q010, from a false switch to the CATAN path. Regression tests also check genuine Monopoly mentions, both games, missing citations and invalid IDs. The Space has its own implementation and has not been patched.

## Generation and grading

Use colab_diagnostic.ipynb as a single private upload at https://colab.research.google.com/. It includes the necessary branch functions, grading infrastructure and four existing questions. It retrieves the pinned public index into runtime memory and checks its SHA256. No rulebook copy, access token, Google Drive mount or remote branch is needed for transfer.

1. Upload the notebook privately. Select **Runtime → Change runtime type → GPU**.
2. In Colab Secrets, grant this notebook access to **HF_TOKEN** for an account with approved Meta Llama 3.2 3B Instruct access.
3. Run all cells. Return **referee_diagnostic_results.zip** privately. It includes raw/final answers, ranked passages and scores, effective condition metadata and review packets, including retrieved text. Keep the runtime connected until the ZIP downloads. Interrupted runs resume while their runtime files persist.

All conditions use pinned meta-llama/Llama-3.2-3B-Instruct revision 0cb88a4f764b7a12671c53f0838cd831a0843b95, FP16, greedy decoding and a 180-new-token limit. A runnable historical no-RAG prompt was absent from the inspected Git and shared Drive notebooks. The newly documented baseline receives the same selected game and question, without evidence or citations. It bypasses routing to isolate model ability. The four-case notebook runs baseline, original RAG, verified evidence and corrected-route k=5 on all four. It additionally runs corrected-route k=3 on Q010. For the other three cases the corrected k=3 path is identical to original. The original routing short circuit gives 17 records from at most 16 generations. CPU fixture testing exercised all 17 record paths, the citation renderer, review export and ZIP creation. It cannot validate Colab authentication, GPU availability or model answers.

The 3B run uses the pinned Space corpus as a shared controlled input. It does not reproduce undocumented historical preprocessing, and it is separate from browser 1B performance. Keep all branch commits, model and index versions with outputs. After receipt, grade raw and final answers separately where validation intervenes. For the four answer-expected cases report inappropriate refusals / 4, with appropriate refusal rate N/A because there are no expected refusals. For citations report ID validity, correct page/section and claim support with denominators of applicable answers and cited claims. Source-free baselines have N/A for citation metrics.

### Historical comparison for context

| Historical common-rubric metric | No RAG | RAG 3 | RAG 5 | RAG 8 |
|---|---:|---:|---:|---:|
| Fully correct / 120 | 13 | 13 | 15 | 11 |
| Mean grade / 2 | .508 | .333 | .400 | .317 |
| Recognized refusal signature on an answer-required case / 109 | 1 | 80 | 73 | 80 |
| Recognized refusal signature on an insufficient-evidence case / 6 | 0 | 6 | 6 | 6 |

Signature counts use the five exact final-message templates in evaluate. They exclude free-text refusals, generic runtime failures, routing and clarification responses. They are a reproducible proxy, not a semantic measure of all refusal behavior. RAG5 had 12 fully-correct gains and ten losses versus baseline. On the four diagnostic questions alone, historical rubric grades were 0,0,1,0 for baseline and 0,0,0,0 for each RAG setting. No historical RAG answer in this subset supplied a citation. Corpus-wide citation accuracy and support cannot be established from the archived traces. The historical support column contains blanks and manual-check placeholders.

### Human check

Give the reviewer human_review.csv and the two source PDF links in README.md. Only the reviewer packet should be shared during grading. Eight deliberately selected historical responses cover partial-answer disagreements, refusals and cited rulings. The packet hides configuration and grades, although writing style and visible sources can reveal the presence of retrieval. Complete the four judgment columns and rationale using the established 0–2 rubric. Mark citation fields N/A on uncited answers. This disagreement-enriched sample measures specific reliability problems and cannot estimate population accuracy.

Coordinator-only decoding, in packet order: Q120 RAG5, Q040 RAG3, Q096 RAG5, Q091 baseline, Q021 RAG5, Q025 RAG3, Q035 RAG5, Q036 RAG5.

## Preprocessing handoff and next gate

UK Monopoly row 153 ends a property-payment condition mid-sentence on PDF page 6. Row 154 begins with its final word on page 7 under a different heading. Ask the preprocessing owner to retain cross-page continuation and both page locators. Acceptance: the complete condition about empty building sites is available as one evidence span and can be cited across pp.6–7. The Q082 short-game distractor also warrants checking whether variant metadata can distinguish short from standard play. No preprocessing files changed. For a teammate corpus, pin its independent hash, map evidence spans to the new chunks and keep router, model, prompt and ranking fixed.

Four deliberately chosen failure cases are a diagnostic panel. If GPU results favor a change, first confirm on a predeclared broader development batch with both games and refusal/clarification cases. Freeze the selected settings before the 23-question topic-grouped holdout. Those questions already have historical exposure. No end-to-end performance gain, holdout result, deployment change or merge is claimed.

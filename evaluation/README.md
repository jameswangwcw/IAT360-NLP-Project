# Evaluation handoff, 8 December 2026

## Corpus and provenance

The frozen question set has 120 existing questions (55 CATAN, 65 Monopoly) and 480 archived final responses. Q001–Q030 match the supplied James Wang Figma screenshot in game, order and scenario. The screenshot's answer key and page references were checked separately. Its most consequential discrepancy is Q018. The UK double-rent restriction on page 3 supports the Figma answer and reverses the original CSV answer. Q009 needed the victory-point exception. Q030 needed the rule for creditor consent to a part-property rent payment.

The archive preserves source grades in separate fields. The original sources remain in Drive. Join by question and configuration, treating blank or N/A baseline chunk size identically and normalizing 3.0, 5.0 and 8.0. All 360 Sheet answers and all 240 filled-CSV answers matched their combined-CSV counterpart after trimming. Question IDs follow first appearance in the combined source. Original reference text is retained on archive rows where revised. The grader's historical notes can contain unsupported causal attributions.

- [Combined CSV, 480 records](https://drive.google.com/file/d/1NwpDXy85jsJi-vg2f_F7nRlLgpVGcNeC/view)
- [Filled CSV, 240 records](https://drive.google.com/file/d/1XqIkEJz6LGYMqeFOmlZkmn7vDWb2SrKu/view)
- [Grading tab, 360 records](https://docs.google.com/spreadsheets/d/1JiJTtzE81UG7rTJe9YxBpzbLPlYx1hEfXt_0MjceIIo/edit#gid=1511138092)
- [CATAN rulebook](https://www.catan.com/sites/default/files/2021-06/catan_base_rules_2020_200707.pdf) and [UK Monopoly rulebook](https://902231.app.netsuite.com/core/media/media.nl?id=488686&c=902231&h=9fc37d8b226fe536bbfe&_xt=.pdf)
- [Evidence index at Space revision ff63125](https://huggingface.co/spaces/kka27/board-game-rules-referee/blob/ff63125c07bd95a37d11022fd8ee7acb843ccf77/index_5.json). Evidence row numbers are zero-based. PDF pages are one-based. Read text and headings together. Candidate rows are non-exhaustive and can contain evidence for only part of a ruling. Scope and routing decisions can legitimately lack a rulebook citation.

The game field is the selected game, including wrong-game cases. Monopoly grading uses the adapted UK rules and accepts equivalent pound/dollar amounts when currency itself is incidental. Category counts inherited from the CSV are 64 edge cases, 44 clear rules, six adversarial and six unanswerable. Expected behaviors were normalized independently. Q070 is conditionally answerable with the interrupted holder's tie rule. Q073, Q088 and Q119 require game selection. Q120 requires correcting a false premise. Q047 distinguishes spending 20 lumber from having enough lumber for two brick. Q057 now lists sources of victory points. Q067 distinguishes beginner and variable placement. Questions cover English text only. Scope, refusal and routing cases are sparse.

Topic-grouped split: 97 development and 23 held out for future choices. Holdout topics include auctions, interrupted roads, seven/discard, house sales, rent in jail, expansions, utilities and hidden development cards. All questions have previously been used and all archived answers have been examined. Related mechanics can still overlap across topics. This split can evaluate a frozen change prospectively on historical questions. It cannot establish generalization to never-seen questions.

## Scoring

Grade 2 requires a correct applicable ruling covering the requested decision, essential conditions and required behavior without material factual error. Grade 1 gives credit for a useful correct component while an important condition, requested step or explanation is missing. Grade 0 applies to a reversed or fabricated central ruling, an irrelevant response, or refusal when an answer is required. In an unsupported case, a useful bounded refusal should explain the limitation if the question requests a source-specific fact. For a clarification, ask for the information that would resolve the case. Equivalent wording is accepted. Extra detail present in a historical reference is only essential when it affects the question. No citation is required for baseline correctness.

Source grades and the later assistant rubric pass are distinct. **combined_grade** replays the original CSV. **correctness** preserves it except for documented adjudications. **rubric_grade** is an assistant review of all archived final outputs under the common rubric. **rubric_note** gives the decision criterion. This review had access to past grades, uses no paid API and has not been independently calibrated with a blinded human reviewer. Agreement with available spreadsheet grades is a historical cross-check. Grader identities and independence are unverified. Treat the secondary grades as provisional. For future manual reviews, score necessary claim coverage, material contradictions, extra unsupported claims, response behavior and citations separately. For example, a valid E1 can point to the wrong rule. Unknown fields stay null.

### Disagreements

| Question and affected conditions | Decision |
|---|---|
| Q076 baseline | 2. UK p.2 gives 1,500 per player. Adapted currency is acceptable. |
| Q091 RAG8 and baseline | 0 for placing harbors on number tokens; 1 for identifying only player pieces. CATAN pp.2,12–13. |
| Q118 RAG3, RAG5, baseline | 1, 1, 0. Transferring deeds alone omits building liquidation and mortgage handling. Auction is wrong for a debt to another player. UK p.6. |
| Q119 baseline | 0. A bare abstention does not request the required game switch. The three RAG replies recognize ambiguity without identifying CATAN and receive 1 in the reconciled archive. |
| Q120 all four | 0. Refusal leaves the false Free Parking claim unanswered. UK p.4 establishes the rest square. |

The filled CSV exposed four further grade conflicts with the combined CSV on Q035 and Q040. Standard Monopoly ends with one solvent player. A wealth-only victory rule is incorrect. Building rights alone partially answer the benefits of a complete group. Additional corrections cover the interrupted-road tie at Q070. Every adjudication retains its source grades and rationale.

## Running the checks

The per-question records preserve the source category alongside the normalized label. The normalized set contains 62 edge cases, 42 common rules, seven unsupported, four adversarial, three routing and two ambiguous questions.

| Archived measure | Baseline | RAG 3 | RAG 5 | RAG 8 |
|---|---:|---:|---:|---:|
| Spreadsheet, grade 2 of 65 paired | 16 | 15 | 17 | 15 |
| Combined CSV, grade 2 of 120 | 23 | 21 | 23 | 19 |
| Source grades after targeted adjudication, grade 2 of 120 | 24 | 19 | 21 | 16 |
| Common-rubric assistant pass, grade 2 of 120 | 13 | 13 | 15 | 11 |
| Common-rubric mean, scale 0–2 | 0.508 | 0.333 | 0.400 | 0.317 |

The common-rubric pass agrees exactly with 201 of 260 available spreadsheet grades. Baseline agreement was 49/65, compared with 51/65, 50/65 and 51/65 for the three RAG conditions. The RAG 5 versus baseline fully-correct comparison has 12 RAG-only wins and 10 baseline-only wins. This narrow difference and the lower average grade do not establish an overall improvement.

From the evaluation directory, Python 3.10+ is sufficient for archive replay and tests.

```sh
python -B evaluate.py --output historical_metrics.json
python -B -m unittest -v test_evaluation
```

The report checks the complete four-condition grid, reports fully correct counts and mean grades, reproduces the fully paired Sheet subset and counts exact final-message signatures. In the 360 RAG rows, 220 final responses carry the generator insufficient-evidence wording, 29 carry the missing-citation wording and 14 carry the empty-retrieval wording. These are observed final texts. Historical raw outputs, scores, index hashes and model revisions are unavailable. Even when the signature matches a code path it cannot establish whether the underlying passages were actually sufficient.

For a reproducible retrieval-only check install numpy, onnxruntime==1.22.1 and tokenizers==0.21.4. Use the pinned Space index above plus model.onnx (under onnx/) and tokenizer.json from the [pinned MiniLM conversion](https://huggingface.co/Xenova/all-MiniLM-L6-v2/tree/751bff37182d3f1213fa05d7196b954e230abad9).

```sh
python -B retrieval_check.py --encoder model.onnx --tokenizer tokenizer.json --index index_5.json --output retrieval_dev.json
```

The CPU run uses attention-mask mean pooling, normalized queries, game-filtered dot products and the Space's top 3 and 0.35 threshold. It bypasses application routing and generation. Six passage self-embeddings reproduced their stored vectors to floating-point precision. For 88 answer-expected development cases with evidence, all returned passages, and 53 included a listed row (22 first, 17 second, 14 third). Mean listed-row recall was 0.471. These metrics measure exact prelisted passages. Overlapping or alternative sufficient evidence can yield a miss. Full claim-level recall needs broader annotation. Changing the index requires corresponding evidence locators and its SHA256, passed with --gold-index-sha. Keep raw indexes private as appropriate.

A content audit of the first ten eligible development cases in dataset order found five sufficient for the core ruling (Q002, Q003, Q006, Q007, Q013), three partially sufficient (Q001 lacks the bank-shortage exception, Q009 lacks the victory-point exception, Q010 lacks the full play eligibility), and two insufficient (Q004 lacks the distance definition, Q011 lacks the Monopoly card rule). The ten are a convenience sample of CATAN questions. Q006 and Q013 demonstrate alternative valid passages despite a listed-row miss. Q010 also fails in the original router before retrieval because of the name of the development card.

## Fresh experiment interface

In Colab, import evaluate.run_cases and notebook_adapter.notebook_adapter with this directory on sys.path. Load the original notebook definitions, model, tokenizer and chosen index. Run the following only when the experiment's scope is approved. Replace all revision placeholders with observed identifiers. The notebook adapter preserves the loaded function's prompt and generation settings. Changing those requires passing a correspondingly changed function or adapter. Config metadata alone does not alter an implementation.

```python
from evaluate import run_cases
from notebook_adapter import notebook_adapter

config = dict(environment="colab-3b", model=GENERATION_MODEL, model_revision=model_revision,
              git_commit=code_commit, preprocessing=corpus_version, index_version=index_sha256,
              retrieval={"top_k": 3, "min_score": 0.35},
              generation={"do_sample": False, "max_new_tokens": 180},
              prompt_version=code_commit, validation_version=code_commit)
answer = notebook_adapter(globals(), generation_model, generation_tokenizer, active_index)
run_path = run_cases(answer, config, output_dir, ids=["Q001", "Q003", "Q006", "Q010"])
```

An alternative adapter receives only game, question and config. Return raw_response (null if generation was bypassed), final_response and ranked retrieved records with text, score, page and section. Keep raw evidence traces local. The runner caches completed questions atomically per dataset and config. Supply distinct pinned revisions for each prompt, model, index and validation variant. Use a separate environment name for browser 1B. Historical no-RAG generation cannot be reproduced until the original prompt and runner are recovered. A newly specified baseline can use the same callback contract and an empty retrieved list.

```sh
python review.py --run-dir path/to/run-hash --output packet.jsonl
python review.py --completed reviewed-packet.jsonl --output scored.jsonl
```

The packet omits the condition label and historical grades; response wording and evidence may still reveal the condition. Mark necessary claim coverage, behavior, contradictions, unsupported claim count and reason before scoring. Leave citation and retrieval fields null if evidence is absent or inapplicable. Assess cited page and section, whether the cited passage entails each claim, appropriateness of clarification or refusal, and retrieval sufficiency separately. Failure classes are source/preprocessing, retrieval, generation, citation validation, routing and evaluation/reference error. Allow multiple classes. A pending semantic review has a null score. Human review of a balanced set of disagreements is the next reliability check. No external evaluator service is required.

## Next experiment

Use Q001 (missing exception), Q003 (sufficient retrieval), Q006 (alternative evidence) and Q010 (routing) to compare normal RAG with verified-evidence generation while logging raw and rendered answers. Predeclare the sample and settings. Then test one supported intervention at a time. The 1B Space and 3B notebook require separate runs. No full inference, preprocessing change, merge or publication is part of this handoff.

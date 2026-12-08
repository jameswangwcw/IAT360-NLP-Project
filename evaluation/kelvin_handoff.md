# GPU diagnosis, corpus comparison and integration decision

## Decision for the manager

Keep the corrected CATAN router. Kelvin's structured CATAN data is a candidate for integration. Keep the adapted UK Monopoly corpus in the submission configuration unless the team deliberately changes the supported edition and reference answers. The original four-case GPU run gave zero correct rulings even with verified evidence. Generation and prompt behavior now take priority over increasing k. No changes were merged or published.

## Actual 3B GPU run

Input ZIP SHA256 **b7c048f9cf8027e52c76205cd9bfcd0918eb3dc4ffec83651e6c5b8c4341002a**. Seventeen distinct question/condition records. Colab Tesla T4, FP16, Transformers 4.53.3, greedy decoding, 180 new tokens, Llama 3.2 3B Instruct at 0cb88a4f764b7a12671c53f0838cd831a0843b95. The compact CSV preserves raw and final text, scores and assessment; the original private ZIP retains passage text and full configuration.

| Condition | Correct / n | Mean (0–2) | Inappropriate refusals | Wrong switches | Cited rulings |
|---|---:|---:|---:|---:|---:|
| New no-RAG baseline | 0/4 | 0 | 4/4 | 0 | 0 |
| Original RAG | 0/4 | 0 | 3/4 | 1 | 0 |
| Original k=3 with fixed router, Q010 only | 0/1 | 0 | 1/1 | 0 | 0 |
| Verified evidence, fixed router | 0/4 | 0 | 4/4 | 0 | 0 |
| Five passages, fixed router | 0/4 | 0 | 4/4 | 0 | 0 |

All four questions require an answer. Appropriate-refusal rate is undefined. Citation accuracy and claim support are undefined because no ruling had a citation. Every one of the 16 raw generations was exactly `INSUFFICIENT_EVIDENCE`. The original router short-circuited Q010 before generation. The renderer translated the sentinel as designed. There was no otherwise correct raw ruling lost to ID validation, and zero paired correctness gains or losses. This establishes abstention at generation on these inputs, not its precise cause or prevalence on the entire dataset.

Q001 shows two independent limitations: normal retrieval omitted the shortage exception, and supplying it directly still produced refusal. Q003 supplies the city-production rule even through normal retrieval. Q006 supplies valid alternative evidence despite an incomplete original gold-row list. Both still produced refusal. Q010 confirms the router fix restores the intended path; passing that path or supplying complete evidence did not yield a ruling. The new baseline also abstained on every question, warranting an instruction-following sanity check.

## What Kelvin changed

Git base d8314858771f47a080c132aade0aecdb8d77cd42 is the common ancestor of the evaluation branch and **origin/kelvin at a0473482d27cc4a7f158d164922a9c5d457b86d7**. Kelvin modified both rulebook text exports and the main notebook. His files matched the two Drive exports after normalizing line endings and the byte-order mark. Re-running his checked-in parser matched the text, section, path, rule type, page fields and URL of all 125 exported 120-word records in sequence. The four-file [Drive folder](https://drive.google.com/drive/folders/1g13_AlId9e6zOHASYYSiPL3pqwvyiwwa) also contains the glossary and index.

| Corpus | Sections / glossary terms | 80-word target | 120-word default | 200-word target | Original five-sentence deployed index |
|---|---:|---:|---:|---:|---:|
| CATAN | 57 / 18 | 129 | 91 | 66 | 118 |
| Monopoly | 25 / 12 | 50 | 34 | 29 | 44 |

Text preparation is now represented by annotated section blocks, per-paragraph PDF page markers, a separate glossary and explicit rule types. Titles and paths distinguish rules, variants, strategy and overview. The committed parser consumes these prepared exports; an automated PDF-to-annotated-text cleaning process is not established by the branch. Paragraphs are grouped within sections, with abbreviation-aware sentence splitting for long paragraphs. Small trailing chunks can be merged above target. Overlap and filtering are optional. Embeddings use section context, type labels and aliases; generation receives the plain passage text. The default export has 90 rule, 14 setup, seven overview, six variant, five reference, two strategy and one note passage.

The notebook also expands **queries** with glossary terms, formats multi-page citations, feeds full section paths and type to the generator, and changes the **generation prompt** for variants and strategy. Its reference-page test accepts any page in the chunk. These are separate changes from preprocessing. The independent comparison leaves query expansion, new prompt and new citation renderer off. Model family, cosine ranking, top three and 0.35 floor are retained.

CATAN identifies the same English fifth-edition 2020 rulebook. Kelvin's Monopoly identifies Hasbro/Parker Brothers US 00009 (2004/2007), with optional Speed Die rules. Both Monopoly PDFs have eight pages. They disagree on a governing rule: UK PDF p.3 forbids double rent if another site is mortgaged; US PDF p.4 permits double rent on the unmortgaged properties. The Git reference's North American header accompanies text containing the UK restriction. Drive-v2 versus original Monopoly is a corpus-and-edition comparison. [CATAN source](https://www.catan.com/sites/default/files/2021-06/catan_base_rules_2020_200707.pdf) · [UK source](https://902231.app.netsuite.com/core/media/media.nl?id=488686&c=902231&h=9fc37d8b226fe536bbfe&_xt=.pdf) · [Kelvin US source](https://www.hasbro.com/common/instruct/00009.pdf)

## Independent retrieval comparison

Both exported indexes were searched over 97 development questions using the same unexpanded questions, pinned MiniLM CPU encoder, normalized query vectors, per-game filter, top 3 and 0.35 floor. SHA256 checks guard the two index versions. No holdout access was needed. The evidence audit covers all 42 answer-expected CATAN development cases and six shared-rule Monopoly cases (Q022, Q035, Q043, Q045, Q076, Q077). An assistant reviewer recorded a witness from **each corpus separately** for each core claim in the top three. The CSV is a crosswalk of rule meanings, not page-number matches. A blank means the top three did not establish that claim. Sufficiency requires all listed core claims, allowing application of a rule to the facts. It does not require every explanatory sentence in the longer reference answer. No blinded second reviewer has validated these judgments.

| Population and measure | Original | Kelvin |
|---|---:|---:|
| CATAN, at least one reviewed claim retrieved | 34/42 (81.0%) | 36/42 (85.7%) |
| CATAN, core claims covered (micro recall) | 43/68 (63.2%) | 48/68 (70.6%) |
| CATAN, sufficient top three | 21/42 (50.0%) | 26/42 (61.9%) |
| Monopoly common-rule panel, hit / sufficient | 5/6 for both | 5/6 for both |
| Monopoly panel, core claims covered | 5/6 | 5/6 |

CATAN sufficiency gains: Q004, Q010, Q047, Q057, Q064, Q066, Q092 and Q099. Regressions: Q007, Q061 and Q094. For example, Q004 now retrieves the distance-rule definition and Q064 retrieves the city cost; Q007 now returns zero passages, and Q094 returns the seven/discard rule for a question about producing on an eight. Q001 still lacks the shortage exception. Neither corpus establishes the standard last-solvent-player win condition in Q035's top three. Broad Monopoly efficacy or edition equivalence cannot be inferred from six common-rule questions.

**Citation metadata.** As a page-level traceability check, for each passage we searched its declared PDF page(s) for any five-word sequence from the passage unique to that page in the corresponding source PDF (lowercase alphanumeric tokens). Matches were CATAN 116/118 original and 91/91 Kelvin, Monopoly 44/44 original and 34/34 Kelvin. Nonmatches are inconclusive. A match validates at least part of the page locator; it does not validate every sentence, heading or generated claim. For Q043 the original UK text has the correct p.5 but attaches the hotel prerequisite to “Houses.” Kelvin's US p.6 “Hotels” record matches both page and heading. For Q076 the US setup chunk spans pp.2–3; the 1,500 amount is on p.3. A renderer that prints only its first page mislocates the evidence. Do not report metadata traceability as model citation accuracy.

Reproduce the ranking using compare_corpora.py with --original, --kelvin, --encoder, --tokenizer and --output. Use the pinned original Space index and MiniLM assets from README.md, and the exact index_120.json from Drive (SHA256 561c08c15cbd27a3d6bf4a8a68581da7c9cb64053d3dfd821d839a53b9bbeff6). Use corpus_rankings.json and evidence_crosswalk.csv for review.

## Bounded generation plan

Upload colab_corpus_comparison.ipynb privately to Colab. Use a GPU and enable notebook access to the HF_TOKEN secret for the gated Meta model. Choose Run all. When prompted, upload the exact private **index_120.json**, not the glossary or a rulebook text file. The notebook fetches and verifies the original index, checks the Kelvin file, and embeds the eight questions, CPU-ranked row locators and original evaluator. Return **development_comparison_results.zip** privately. It includes rulebook passages. No branch push, Drive mount or public file share is required.

| Arm | Corpus | Application |
|---|---|---|
| A | None | Same documented fresh no-RAG baseline |
| B | Original | Original router, RAG instruction and renderer |
| C | Original | Corrected router and concise evidence-first system instruction |
| D | Kelvin | Original router, instruction and renderer |
| E | Kelvin | Same candidate as C |

There are six answer cases (Q001, Q003, Q006, Q010, Q045, Q076), an off-topic refusal (Q074) and a clarification (Q113). All are development cases. Freeze decoding, model revision, questions, raw-query ranking, thresholds and rubric. The four-case diagnosis supports testing a shorter prompt; it has not demonstrated that prompt works. Citation checks remain identical. Neutral arithmetic is a separate one-call runtime control; it also records the leading input IDs to aid diagnosis of chat-template serialization. It does not enter game scores. Forty case records, at most 41 model calls including the probe; routing and empty retrieval can reduce actual calls. Notebook smoke tests exercised all 40 record paths with a fixture generator. Real A–E GPU results remain pending.

Compare B–D and C–E within CATAN for corpus effects, and B–C and D–E for application effects. Q010 combines prompt and routing changes; the returned original GPU run already isolates its router-only effect. Report Monopoly separately because its source edition changes. For a mixed candidate with Kelvin CATAN and retained UK Monopoly, combine the corresponding **per-game** arms explicitly; test the resulting integrated application independently before deployment. Score fully correct rate, mean grade, answer-case refusals, appropriate refusal and clarification, paired gains/losses, valid IDs and semantic support. Record denominators; each special behavior has only one example.

Select a candidate only after checking the paired eight-case outcomes, behavior regressions and unsupported rulings. If evidence is mixed, retain the original settings or run one further predeclared development batch. Freeze code, corpus hash, prompt, model and thresholds before a single run on the 23 historically exposed holdout questions. No holdout run has started.

## Integration plan

1. Keep the existing Q010 fix (f881660). The candidate prompt lives only in the experiment. No production or Space change is justified by the all-refusal results alone.
2. Stage Kelvin CATAN as a versioned input alongside the existing adapted UK Monopoly input. Ask Kelvin for structured UK Monopoly data if the team wants both games on one schema. Alternatively support the US edition explicitly with its own UI label, answer key and PDF citations.
3. Keep new index fields optional on legacy inputs. Retain page ranges for scoring and rendering, distinguish PDF from printed pages, and ensure a missing path or rule_type cannot break older inputs. The current browser hardcodes index_5.json and its retrieval semantics differ from Kelvin's query expansion.
4. Review the shared notebook deliberately. Git trees diverge from d831485. Both branches touch the notebook, while Kelvin also replaces the two legacy root filenames and assumes a different Drive directory. Selecting Kelvin's notebook wholesale loses the Q010 fix; overwriting the original text breaks the original parser. Evaluation-only files are independent. A clean textual merge would not solve these behavioral conflicts.
5. Evaluate query expansion, variant instructions and renderer changes separately if needed. Request approval before branch integration or publication. Verify the deployed 1B separately. The ZIPs, complete indexes and PDFs remain private.

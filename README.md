# Board Game Rules Referee

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jameswangwcw/IAT360-NLP-Project/blob/main/board_game_rules_referee.ipynb)

IAT 360 · Team 5 · Option 2

Ask a question about base CATAN or adapted UK Monopoly and get a short ruling that cites the rulebook page or section. Players select the game before asking so the search stays within the right rulebook.

## Getting started

1. Put `Catan_Base_Rulebook.txt` and `Monopoly_Rulebook.txt` in **My Drive → IAT 360 Project Files → NLP project**. If the shared project folder only appears under **Shared with me**, add a shortcut to **My Drive**.
2. Open the notebook in Colab and run the Drive setup cell. Authorize the mount and edit the folder path in that cell if your shortcut is elsewhere.
3. Run the data and retrieval cells. For Llama answers, use a GPU runtime and add an `HF_TOKEN` with model access to Colab Secrets. Set `LOAD_GENERATION_MODEL = False` for a retrieval-only preview.

## Data and evaluation

- The initial corpus is 24 PDF pages across the two games. Extract plain text, remove repeated headers and footers, and preserve the page and section headings. Label each chunk with the game, edition, PDF page, printed page when it differs, section, rule category, and source URL. [Base CATAN rulebook (16 pages)](https://www.catan.com/sites/default/files/2021-06/catan_base_rules_2020_200707.pdf) · [Classic Monopoly GB rulebook (8 pages)](https://902231.app.netsuite.com/core/media/media.nl?id=488686&c=902231&h=9fc37d8b226fe536bbfe&_xt=.pdf)
- Embed chunks with `all-MiniLM-L6-v2` and store them in a searchable pandas DataFrame, following the Week 2 RAG lab. Filter rows by the selected game before ranking them. Compare 3-, 5-, and 8-sentence chunks by how often the correct page or section appears in the top results.
- Use Llama 3.2 3B Instruct to generate a short ruling with the retrieved passage’s page and section. Ask for clarification if the game is unclear or ask the player to switch if they name a different game. Decline off-topic questions and questions without enough rulebook evidence. [Model card](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct)
- Write and verify 120 questions (30 per team member) spanning common rules, edge cases, unanswerable questions, and adversarial prompts. Compare the same model with and without retrieval. Grade each answer as correct, partially correct, or incorrect, check whether cited pages or sections match the answer key, and flag any ruling the rulebook fails to support.
- Check how wording and language affect answers. Check publisher terms before sharing extracted rulebook text. Keep credentials in Colab Secrets and document how player questions are received, cleaned, and stored in each deployment.

## Repository structure and configurations

| Path | Role |
| --- | --- |
| `board_game_rules_referee.ipynb` and the two root rulebook exports | Default Colab implementation with base CATAN and adapted UK Monopoly. |
| `evaluation/` | Question sets, evaluator, archived results, retrieval diagnostics, evidence crosswalk, regression tests, and private Colab experiment recipes. |
| `experiments/kelvin/` | Structured preprocessing notebook and separate annotated CATAN and US Monopoly inputs in this local integration. |

The default notebook follows the Week 2 RAG approach. It indexes sentence chunks with MiniLM, searches the selected game, and uses five-sentence chunks, top three retrieval, a 0.35 generation similarity floor, and the original Llama 3.2 3B Instruct prompt and citation renderer. The Q010 routing correction keeps a CATAN question about the Monopoly development card in CATAN. Use the two root exports with this notebook. The original archive and experiment controls retain their historical settings, including the old router where called for.

Kelvin's `board_game_rules_referee_structured_us_monopoly.ipynb` expects its annotated files in the separate Drive `rulebooks_v2` folder or at an edited `data_dir`. It includes section paths, rule types, page ranges and glossaries. It compares 80-, 120-, and 200-word chunk targets and defaults to 120. Its glossary query expansion, variant and strategy instructions, and citation rendering run only in that notebook. Its Monopoly data uses Hasbro US 00009, including optional Speed Die rules. Its mortgage/rent rule differs from the adapted UK edition, so use edition-specific references. Keep the structured exports and generated indexes private pending verified redistribution permission.

The retrieval comparison uses unexpanded queries and fixed ranking settings to isolate the corpus comparison. The private Colab recipes retain the original controls, corrected router, and candidate evidence-first prompt for comparison. Input hashes and reproduction details are recorded in the evaluation handoff. [Evaluation guide](evaluation/README.md) · [Technical handoff](evaluation/kelvin_handoff.md)

## Findings and remaining work

The four-case GPU diagnostic recorded zero correct rulings. Q010 reached generation after the routing fix, but the model still abstained with verified evidence. Structured CATAN improved top-three evidence sufficiency from 21/42 to 26/42 in the reviewed development cases, with three regressions. The six shared-rule Monopoly cases cannot establish edition equivalence. The independent evidence review, real A–E GPU comparison, integrated configuration validation, and holdout run remain pending.

Kelvin should confirm redistribution permission for the structured exports and provide the preparation steps for the annotated inputs. If the team adopts structured preprocessing for both default games, prepare an adapted UK Monopoly export or define a separately labeled US configuration with its own answer key and citations.

## Course references

- [Week 2 RAG notebook](https://github.com/IAT-ExploringAI-2026/NLP-Week2-Text-Generation/blob/main/Retrieval_Augmented_Generation_%28RAG%29.ipynb) for the pandas retrieval method.
- [Week 2 text generation](https://github.com/IAT-ExploringAI-2026/NLP-Week2-Text-Generation) for the Llama lab.
- [Week 1 text classification](https://github.com/IAT-ExploringAI-2026/NLP-Week1-Text-Classification) for embeddings and evaluation.

# Board Game Rules Referee

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jameswangwcw/IAT360-NLP-Project/blob/main/board_game_rules_referee.ipynb)

IAT 360 · Team 5 · Option 2

A Colab-based rules assistant for **base CATAN** and **classic Parker Brothers Monopoly**. It retrieves relevant passages from the included structured rulebook exports, ranks them with sentence embeddings, and can use Llama 3.2 1B Instruct to produce a short ruling with source citations.

## Repository contents

| File | Purpose |
| --- | --- |
| [`board_game_rules_referee.ipynb`](board_game_rules_referee.ipynb) | Main Colab notebook: rulebook parsing, chunking, retrieval, answer generation, and evaluation. |
| [`Catan_Base_Rulebook.txt`](Catan_Base_Rulebook.txt) | Structured text export for base CATAN, 5th English-language edition. |
| [`Monopoly_Rulebook.txt`](Monopoly_Rulebook.txt) | Structured text export for Parker Brothers classic Monopoly rules, including optional Speed Die sections. |
| [`README.md`](README.md) | Project documentation. |
| [`.gitattributes`](.gitattributes) | Git/LFS attributes configuration. |

## How it works

1. The notebook reads rulebook files containing `SECTION`, `GLOSSARY`, and corpus metadata blocks.
2. Rule text is split into configurable chunks of at most 80, 120, or 200 words.
3. `sentence-transformers/all-MiniLM-L6-v2` embeds each chunk and its section metadata.
4. A game-specific pandas index prevents CATAN and Monopoly passages from being mixed during retrieval.
5. Player-friendly terms are expanded using the built-in glossaries, for example "sheep" to "wool" or "stations" to "railroads".
6. The top three passages are used as evidence. Generated answers may cite evidence IDs and include the edition, PDF page, and section.
7. The answer generator can abstain, ask for clarification, or refuse unsupported citations.

The default chunk size is **120 words**, and the generation relevance threshold is initially set to **0.35**.

## Run in Colab

1. Open the notebook with the Colab badge above.
2. Mount Google Drive.
3. In the notebook's `data_dir`, place or create the rulebook exports at:

   ```text
   My Drive/IAT 360 Project Files/NLP project/rulebooks_v2/
   ```

   Both `Catan_Base_Rulebook.txt` and `Monopoly_Rulebook.txt` must use their exact filenames.

4. Run the notebook from top to bottom. It will produce 125 passages at the 120-word setting: 91 CATAN chunks and 34 Monopoly chunks.
5. Set `LOAD_GENERATION_MODEL = False` for a retrieval-only preview.

### Llama generation

For generated rulings:

- Enable a CUDA GPU runtime in Colab.
- Request access to `meta-llama/Llama-3.2-1B-Instruct` on Hugging Face.
- Add a Hugging Face token named `HF_TOKEN` to Colab Secrets.
- Set `LOAD_GENERATION_MODEL = True`.

The notebook loads the gated model as `meta-llama/Llama-3.2-1B-Instruct` in float16. Keep credentials in Colab Secrets rather than committing them to the repository.

## Search and answer features

- Game routing: only CATAN or Monopoly is accepted.
- Cross-game routing: a mismatch between the selected game and a named game asks the player to switch.
- Evidence filtering: retrieval is restricted to the selected game.
- Citation handling: answers are checked for valid `[E1]`, `[E2]`, or `[E3]` evidence IDs.
- Rule type awareness: variant, setup, overview, strategy, reference, and note passages are distinguished from standard rules.
- Retrieval preview: no GPU or Hugging Face credentials are required when generation is disabled.

## Exported retrieval assets

The notebook can export the active search index and glossaries into the same Google Drive folder:

- `index_120.json`
- `glossary.json`

These exported assets contain passage text, page and section metadata, embeddings, and game-specific glossary aliases. They are useful for separating retrieval from generation or deploying the search index in another application.

## Evaluation

The notebook includes an evaluation workflow that compares:

- baseline answers with no retrieved evidence;
- RAG with 80-word chunks;
- RAG with 120-word chunks;
- RAG with 200-word chunks.

It expects a Google Drive file named `Answer key.csv` with 120 questions. It generates four answers per question: 480 model calls in total. Results are saved incrementally to `eval_results.csv`, and the notebook exports `grading_sheet.csv` for manual grading.

The workflow reports automatic response behavior accuracy for answer, decline, and clarification responses. Final answer correctness is intended to be graded manually. The notebook warns that using the same 120 questions to tune the chunk size and threshold makes the reported accuracy optimistic.

## Important data notes

- CATAN evidence uses printed pages from the included base-game export.
- Monopoly evidence uses PDF pages because its source text has no printed page numbers.
- The Monopoly export includes optional Speed Die rules as variant sections; the classic rules are also preserved.
- Some passages are setup, reference, strategy, overview, or variant material rather than standard rules.
- The system is designed to cite evidence rather than invent a ruling.
- The repository contains text exports for local and Colab use, not a self-contained web application or deployment configuration.

## Course references

- [Week 2 RAG notebook](https://github.com/IAT-ExploringAI-2026/NLP-Week2-Text-Generation/blob/main/Retrieval_Augmented_Generation_(RAG)_notebook.ipynb)
- [Week 2 text generation](https://github.com/IAT-ExploringAI-2026/NLP-Week2-Text-Generation)
- [Week 1 text classification](https://github.com/IAT-ExploringAI-2026/NLP-Week1-Text-Classification)

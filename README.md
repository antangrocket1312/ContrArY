<div align="center">

# ContrArY

**Summarizing Online Discussions: From Conversation Threads to Contrastive Argument Hierarchy**

</div>

This repository contains the reproducibility package for **ContrArY**, a multi-stage LLM framework for summarizing online discussion threads into a **contrastive argument hierarchy**.

ContrArY is designed for discussions where users reply to one another, challenge prior comments, and develop competing viewpoints over multiple levels of a thread. Instead of producing only a flat textual summary, ContrArY represents recurring arguments as hierarchy nodes. Each node contains a summarized claim, supporting reasons, and reason prevalence counts. Edges between nodes represent opposing relations grounded in direct reply interactions.

![ContrArY task overview](diagram/Contrary_Overview.png)

## Task

Given an online discussion post with comments and reply-to relations, ContrArY generates a directed forest of contrastive arguments:

- Each node summarizes a cluster of similar arguments as a claim with supporting reasons.
- Each reason includes a prevalence count reflecting how many original reasons support that point.
- Each parent-child edge indicates that the child argument frequently replies to and opposes the parent argument.
- The hierarchy is constructed recursively so that deeper levels capture debate evolution across nested replies.

This task differs from standard conversation summarization, Key Point Analysis, and claim-reason quantitative summarization because it jointly models:

- argument content: claims and supporting reasons;
- argument prevalence: how often reasons occur in the discussion;
- conversational structure: reply-to links between comments;
- contrastive structure: opposition between arguments across the thread.

## Framework

ContrArY consists of three stages.

### 1. Argument Elements Extraction

Comments are converted into argument elements. Each argument element contains a claim and a set of supporting reasons. The extraction step uses the comment's conversational context, including ancestor comments, to recover implicit references that are common in threaded discussions.

### 2. Collaborative Contrastive Claim-Reason Clustering

ContrArY clusters primary arguments and opposing arguments together. A primary cluster is built from parent comments, while opposing clusters are built from direct child replies. The clustering process jointly refines claim clusters and reason sub-clusters so that the resulting pairs are coherent, contrastive, and grounded in reply relations.

### 3. Contrastive Argument Hierarchy Generation

The contrastive clustering procedure is applied recursively using breadth-first search. Each discovered opposing cluster becomes a new primary cluster for the next level of the hierarchy. The final hierarchy summarizes the debate storyline from broad opposing viewpoints to deeper sub-debates.

![ContrArY framework](diagram/Contrary_Framework.png)

## Repository Layout

The repository is organized as a reproducibility artifact. The notebooks are the main execution surface, while `prompt/` and `utils/` contain the prompt templates and helper functions used by the inference notebooks.

```text
.
+-- data/
|   +-- convosumm_raw/              # Original ConvoSumm-style source/target files
|   +-- convosumm_reply_recovered/  # Recovered reply structures and argument extraction artifacts
|   +-- scraping/                   # Metadata and scraping artifacts used to recover reply trees
+-- diagram/                        # Figures used in the paper and README
+-- evaluation/
|   +-- RQ2/                        # Textual quality evaluation notebooks and metric utilities
|   +-- RQ3/                        # Claim-reason support evaluation notebook
|   +-- RQ4/                        # Quantification and reply-grounded matching notebooks
+-- inference_output/               # Stage-wise ContrArY inference outputs and hierarchy PDFs
+-- notebook/
|   +-- nyt/                        # NYT reply recovery and ContrArY inference notebooks
|   +-- reddit/                     # Reddit reply recovery and ContrArY inference notebooks
|   +-- stack/                      # StackExchange reply recovery and ContrArY inference notebooks
+-- prompt/                         # Prompt templates for extraction, clustering, and generation
+-- utils/                          # Shared OpenAI prompting and dataset-specific clustering helpers
+-- requirements.txt
+-- README.md
```

Each dataset folder under `notebook/` contains:

```text
+-- Reply_Recover.ipynb       # Reconstruct reply-to relations for the dataset
+-- Contrary_Inference.ipynb  # Run ContrArY inference stages and read generated outputs
```

Example inference notebook: [notebook/reddit/Contrary_Inference.ipynb](notebook/reddit/Contrary_Inference.ipynb).

## Data

ContrArY is evaluated on the three ConvoSumm benchmark domains:

- **NYT**: New York Times news comments.
- **Reddit**: discussion forum threads.
- **StackExchange**: community question-answering discussions.

The original ConvoSumm files are stored under `data/convosumm_raw/`. Because ConvoSumm does not preserve full reply-to structures, this repository also includes recovered thread structures under `data/convosumm_reply_recovered/`.

The recovery process uses different sources by domain:

- Reddit reply trees are recovered from re-scraped original discussion threads.
- NYT reply trees are recovered from the public NYT Comments dataset.
- StackExchange reply structure is reconstructed from StackExchange data dumps.

## Reply-Relation Recovery

ConvoSumm provides online discussion inputs and reference summaries, but it does not preserve the full reply-to relations between comments. ContrArY requires these relations because opposition in the hierarchy is grounded in parent-child reply interactions, not only semantic disagreement. We therefore recover comment trees beyond the released ConvoSumm source files before running argument extraction, clustering, and hierarchy construction.

The recovery process follows the data source available for each benchmark domain:

- **Reddit**: original discussion threads are re-scraped and matched back to ConvoSumm examples. The paper excludes comments posted after the release of ConvoSumm so that the recovered structure remains aligned with the benchmark instance.
- **NYT**: comment trees are recovered from the public NYT Comments dataset and matched to the corresponding ConvoSumm NYT examples.
- **StackExchange**: reply structure is reconstructed from public StackExchange data dumps, using post/comment metadata to rebuild parent-child relations.

The recovered files are stored by dataset under `data/convosumm_reply_recovered/`. Each dataset folder contains a serialized structure file for programmatic loading, an Excel version for inspection, and a `summary_claim_reason_extracted/` subfolder. The `summary_claim_reason_extracted/` files contain claim-reason structures extracted from the reference summaries and are used as the ground truth for RQ2 textual quality evaluation.

```text
data/convosumm_reply_recovered/
+-- nyt/
|   +-- nyt_convosumm_recovered_structure.pkl
|   +-- nyt_convosumm_recovered_structure.xlsx
|   +-- summary_claim_reason_extracted/
+-- reddit/
|   +-- reddit_convosumm_recovered_structure.pkl
|   +-- reddit_convosumm_recovered_structure.xlsx
|   +-- summary_claim_reason_extracted/
+-- stack/
|   +-- stack_convosumm_comments_merged_archive.pkl
|   +-- stack_convosumm_comments_merged_archive.xlsx
|   +-- stack_convosumm_posts_merged_archive.pkl
|   +-- stack_convosumm_posts_merged_archive.xlsx
|   +-- summary_claim_reason_extracted/
```

Example recovered dataset folder: [data/convosumm_reply_recovered/reddit/](data/convosumm_reply_recovered/reddit/).

## Installation

We recommend using a fresh Conda environment with Python 3.9.

```bash
conda create --name contrary python=3.9
conda activate contrary
```

Install PyTorch according to your hardware. For CUDA 11.8:

```bash
conda install pytorch torchvision torchaudio pytorch-cuda=11.8 -c pytorch -c nvidia
```

For CPU-only use:

```bash
conda install pytorch torchvision torchaudio cpuonly -c pytorch
```

Then install the remaining dependencies:

```bash
pip install -r requirements.txt
```

Note: `requirements.txt` currently includes dependencies for the main framework, notebooks, evaluation scripts, and baseline utilities. If installation conflicts occur, install the core framework dependencies first, then install evaluation-specific packages in a separate environment.

## Reproducibility Workflow

The current reproducibility workflow is notebook-based. For each dataset, run the notebooks in this order:

```text
notebook/<dataset>/Reply_Recover.ipynb
notebook/<dataset>/Contrary_Inference.ipynb
```

Use `nyt`, `reddit`, or `stack` as the dataset name. The notebooks are dataset-specific because reply recovery, source metadata, and some intermediate fields differ across NYT, Reddit, and StackExchange.

`Reply_Recover.ipynb` reconstructs or loads reply-to relations beyond the original ConvoSumm files. `Contrary_Inference.ipynb` then runs the framework stages:

- Stage 1: argument proposition extraction from comments, and from posts for StackExchange.
- Stage 2: collaborative contrastive claim-reason clustering.
- Stage 3: contrastive argument hierarchy generation and PDF output.
- Claim-reason extraction from generated argument statements for downstream evaluation.

The notebooks use prompt templates from `prompt/` and helper functions from `utils/`. The OpenAI-backed inference cells require an OpenAI API client configured in the notebook environment.

## Prompts and Utilities

Prompt templates are stored as plain text files so the LLM instructions used in the paper are inspectable:

```text
prompt/
+-- generated_argument_claim_reason_extraction.txt
+-- rq3_claim_reason_support_evaluation.txt
+-- rq4_quantification_evaluation.txt
+-- s1_argument_extraction.txt
+-- s2_primary_agent.txt
+-- s2_opposing_agent.txt
+-- s3_arg_hierarchy_generation.txt
```

The `s1_*`, `s2_*`, and `s3_*` prompts support the main ContrArY inference pipeline. `generated_argument_claim_reason_extraction.txt` extracts claim-reason structure from generated argument statements for downstream evaluation. `rq3_claim_reason_support_evaluation.txt` supports claim-reason logical support verification, and `rq4_quantification_evaluation.txt` supports matching generated reasons back to source comments and reply-grounded evidence.

The utility modules contain shared prompting helpers and dataset-specific clustering helpers:

```text
utils/
+-- prompting.py
+-- nyt/collaborative_clustering.py
+-- reddit/collaborative_clustering.py
+-- stack/collaborative_clustering.py
```

`utils/prompting.py` loads prompt templates and wraps OpenAI chat completions. The dataset-specific `collaborative_clustering.py` files provide helper functions for searching associated parent-child claims and assigning IDs during collaborative contrastive clustering.

## Outputs

The repository stores several levels of output artifacts:

- `data/convosumm_reply_recovered/`: recovered reply structures and extraction artifacts used as input to ContrArY.
- `inference_output/`: stage-wise outputs from ContrArY inference and generated hierarchy PDFs.
- `evaluation/`: research-question-oriented notebooks and utilities for computing paper evaluation metrics.

Each dataset under `inference_output/` follows the same stage-oriented layout:

```text
inference_output/<dataset>/
+-- s1_arg_propositions/                 # Raw batch outputs from Stage 1
+-- s1_arg_propositions*.pkl             # Aggregated Stage 1 argument propositions
+-- s2_collab_contrastive_clustering/    # Raw batch outputs from Stage 2
+-- s2_collab_contrastive_clustering.pkl # Aggregated Stage 2 clusters
+-- s3_arg_hierarchy_generation/         # Raw batch outputs from Stage 3
+-- s3_arg_hierarchy_generation.pkl      # Aggregated Stage 3 hierarchy data
+-- s3_arg_hierarchy_generation_claim_reason_extracted/
                                          # Claim-reason extraction from generated arguments
+-- s3_hierarchy_output/                 # Generated hierarchy PDFs
```

StackExchange includes separate Stage 1 post and comment outputs because both question/answer posts and comments are used during reconstruction and inference.

Example output folder: [inference_output/reddit/](inference_output/reddit/).

### Hierarchy PDF Outputs

The `s3_hierarchy_output/` folder stores the final visualized contrastive argument hierarchies generated by Stage 3. Each PDF corresponds to one discussion instance and uses the discussion title as the filename when available.

Inside each PDF, hierarchy nodes summarize recurring arguments as claim-reason statements. Parent-child links represent reply-grounded opposition between arguments, and reason prevalence counts indicate how many extracted source reasons support each summarized reason.

Example hierarchy output folder: [inference_output/reddit/s3_hierarchy_output/](inference_output/reddit/s3_hierarchy_output/).

A hierarchy output example:
![Hierarchy output example](diagram/Hierarchy_PDF_Example.png)

## Evaluation

The paper evaluates ContrArY along four main questions:

- Whether connected hierarchy nodes express valid opposing arguments.
- Whether generated claims and reasons summarize the reference content well.
- Whether generated reasons logically support their claims.
- Whether reason prevalence and reply-grounded argument matching are accurate.

The `evaluation/` folder is organized by research question rather than by dataset. This mirrors the paper evaluation: each RQ folder contains the notebook or notebooks needed for that evaluation, and an RQ can either use one combined notebook across datasets or separate notebooks for NYT, Reddit, and StackExchange. The current repository includes notebook support for RQ2, RQ3, and RQ4.

```text
evaluation/
+-- RQ2/
|   +-- Contrary_NYT_Textual_Evaluation.ipynb
|   +-- Contrary_Reddit_Textual_Evaluation.ipynb
|   +-- Contrary_Stack_Textual_Evaluation.ipynb
|   +-- KeyPoint-Analysis/              # Adapted KPA/BARTScore/BLEURT/ROUGE utilities
+-- RQ3/
|   +-- Contrary_Claim_Reason_Evaluation.ipynb
|   +-- claim_verification_annotation/  # Saved claim-reason verification artifacts
+-- RQ4/
    +-- Contrary_NYT_Quantification_Evaluation.ipynb
    +-- Contrary_Reddit_Quantification_Evaluation.ipynb
    +-- Contrary_Stack_Quantification_Evaluation.ipynb
    +-- quantification_evaluation/      # Saved matching/annotation artifacts
```

`RQ2/` evaluates textual quality of generated claims and reasons against ground-truth claim-reason structures extracted from reference summaries under `data/convosumm_reply_recovered/*/summary_claim_reason_extracted/`. It uses BARTScore, BLEURT, and ROUGE-style metrics, and is split into one notebook per dataset because dataset-specific loading and preprocessing are easier to inspect separately.

`RQ3/` evaluates whether generated reasons logically support their associated claims. It is currently implemented as a combined notebook and stores saved verification outputs under `claim_verification_annotation/`.

`RQ4/` evaluates whether generated hierarchy reasons can be traced back to source comments, and whether those matches also preserve parent-child reply relations. It is split into one notebook per dataset and stores saved matching outputs under `quantification_evaluation/`.

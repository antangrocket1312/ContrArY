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
|   +-- KeyPoint-Analysis/          # Adapted KPA/BARTScore evaluation utilities
|   +-- nyt/                        # NYT evaluation notebooks/artifacts
|   +-- reddit/                     # Reddit evaluation notebooks/artifacts
|   +-- stack/                      # StackExchange evaluation notebooks/artifacts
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

The recovered files are stored by dataset under `data/convosumm_reply_recovered/`. Each dataset folder contains a serialized structure file for programmatic loading, an Excel version for inspection, and a `full_kp_extractions/` subfolder containing argument-extraction artifacts used by later stages.

```text
data/convosumm_reply_recovered/
+-- nyt/
|   +-- nyt_convosumm_recovered_structure.pkl
|   +-- nyt_convosumm_recovered_structure.xlsx
|   +-- full_kp_extractions/
+-- reddit/
|   +-- reddit_convosumm_recovered_structure.pkl
|   +-- reddit_convosumm_recovered_structure.xlsx
|   +-- full_kp_extractions/
+-- stack/
|   +-- stack_convosumm_comments_merged_archive.pkl
|   +-- stack_convosumm_comments_merged_archive.xlsx
|   +-- stack_convosumm_posts_merged_archive.pkl
|   +-- stack_convosumm_posts_merged_archive.xlsx
|   +-- full_kp_extractions/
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
- KP extraction for KPA-style evaluation where used.

The notebooks use prompt templates from `prompt/` and helper functions from `utils/`. The OpenAI-backed inference cells require an OpenAI API client configured in the notebook environment.

## Prompts and Utilities

Prompt templates are stored as plain text files so the LLM instructions used in the paper are inspectable:

```text
prompt/
+-- kp_extraction.txt
+-- s1_argument_extraction.txt
+-- s2_primary_agent.txt
+-- s2_opposing_agent.txt
+-- s3_arg_hierarchy_generation.txt
```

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
- `evaluation/`: notebooks and scripts used to compute textual quality, opposition quality, reason support, and matching metrics.

Each dataset under `inference_output/` follows the same stage-oriented layout:

```text
inference_output/<dataset>/
+-- full_kp_extractions/                 # KP extraction artifacts
+-- s1_arg_propositions/                 # Raw batch outputs from Stage 1
+-- s1_arg_propositions*.pkl             # Aggregated Stage 1 argument propositions
+-- s2_collab_contrastive_clustering/    # Raw batch outputs from Stage 2
+-- s2_collab_contrastive_clustering.pkl # Aggregated Stage 2 clusters
+-- s3_arg_hierarchy_generation/         # Raw batch outputs from Stage 3
+-- s3_arg_hierarchy_generation.pkl      # Aggregated Stage 3 hierarchy data
+-- s3_hierarchy_output/                 # Generated hierarchy PDFs
```

StackExchange includes separate Stage 1 post and comment outputs because both question/answer posts and comments are used during reconstruction and inference.

Example output folder: [inference_output/reddit/](inference_output/reddit/).

## Evaluation

The paper evaluates ContrArY along four main questions:

- Whether connected hierarchy nodes express valid opposing arguments.
- Whether generated claims and reasons summarize the reference content well.
- Whether generated reasons logically support their claims.
- Whether reason prevalence and reply-grounded argument matching are accurate.

The evaluation folder includes adapted Key Point Analysis and BARTScore resources used by the benchmark comparisons. These utilities support the evaluation of KPA-style baselines described in the paper **"Do You Hear The People Sing? Key Point Analysis via Iterative Clustering and Abstractive Summarisation"**.

## Repository Status

This repository is being prepared as the final reproducibility release. At the moment it contains the paper-facing data organization, diagrams, prompt templates, dataset notebooks, helper utilities, evaluation resources, and generated outputs.

Before public release, we recommend checking:

- whether large generated PDFs in `inference_output/*/s3_hierarchy_output/` should remain tracked or be released separately;
- whether filename encoding for hierarchy PDFs is normalized across platforms;
- whether `.idea/` and notebook checkpoints are excluded from version control;
- whether `requirements.txt` should be split into `requirements-core.txt` and `requirements-eval.txt`;
- whether every notebook section has stable execution instructions and expected output paths.

## Citation

If you use this repository, please cite:

```bibtex
@inproceedings{contrary2027,
  title = {Summarizing Online Discussions: From Conversation Threads to Contrastive Argument Hierarchy},
  author = {TBD},
  booktitle = {Proceedings of the AAAI Conference on Artificial Intelligence},
  year = {2027}
}
```

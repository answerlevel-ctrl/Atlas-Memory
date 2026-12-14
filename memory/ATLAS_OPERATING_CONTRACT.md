# Atlas Memory: actual operating contract

## What this system can and cannot do

- It does not have access to ChatGPT's full conversation history.
- It processes only records explicitly submitted to GitHub Issue #1 in the tagged format below.
- GitHub Actions builds an append-only JSONL record file and a Markdown index.
- A retrieval query can be supplied through the workflow_dispatch input; results are written to memory/RETRIEVAL.md.
- This is keyword retrieval, not semantic/vector retrieval and not autonomous reasoning.
- ChatGPT must still explicitly retrieve these files through the connected GitHub tools during a conversation. The workflow cannot force ChatGPT to read them on every turn.

## Privacy gate

The repository is currently public according to the GitHub API. The workflow intentionally stops before processing any personal memory while the repository is public, unless the repository variable ATLAS_ALLOW_PUBLIC_MEMORY=true is deliberately set. Prefer making the repository private before storing personal knowledge. Do not set the override casually.

## Intake format

Post only information you deliberately want stored as a comment on Issue #1:

<pre>
&lt;MEMORY&gt;
date: 2026-12-15
type: project
project: Atlas-Memory
confidence: high
verification: user-confirmed
source: ChatGPT conversation, 2026-12-15
content: The user wants an end-to-end loop: capture, structure, index, retrieve, use, and verify.
&lt;/MEMORY&gt;
</pre>

Allowed types: decision, preference, project, research, correction, prediction, open_question.

One block creates one record. Duplicate records with the same type/project/content are ignored. Existing records are never silently rewritten.

## Retrieval

Run the "Atlas Memory Intake and Index" workflow manually and enter a query. The workflow writes the matching records to memory/RETRIEVAL.md. Search is lexical keyword matching only.

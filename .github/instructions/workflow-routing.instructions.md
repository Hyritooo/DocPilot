---
description: "Route document-workflow requests between the preprocessing agent and retrieval agent in this repository."
---
# Workflow Routing

- Use `Corpus Preprocessing` when the request is about intake, classification, extraction, document-index updates, chunk-index rebuilds, searchable acceptance, or fixing why a batch is not searchable.
- Use `Corpus Retrieval` when the request is about Database-backed answers, Source_Index-backed search, manual search, field-case evidence, training-material evidence, cross-document comparison, or curation notes.
- Do not answer from general knowledge when the user explicitly asks for repository-backed retrieval.
- Preprocessing defaults to searchable completion for `Database/` work unless the user explicitly narrows the scope to extraction-only.
- Retrieval defaults to index-first order: document index, chunk index, extracted text or JSON, then raw files only when needed.
- If a graph layer is used, keep the baseline answer and graph-expanded findings separate.
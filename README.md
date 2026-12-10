# langchain-h-rots

[![CI](https://github.com/hallymgitoslab/langchain-h-rots/actions/workflows/ci.yml/badge.svg)](https://github.com/hallymgitoslab/langchain-h-rots/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

**Semantic table preprocessing for LangChain RAG pipelines, powered by [H-ROTS](https://github.com/hallymgitoslab/H-ROTS).**

Complex HTML tables carry hierarchical headers, merged cells and row context that can be difficult to preserve when converting documents to plain text. `HROTSTransformer` adapts H-ROTS to LangChain's standard `BaseDocumentTransformer` interface.

- FullPath and Compact semantic serialization using the upstream H-ROTS engine.
- Processes multiple top-level tables; supported nested tables are handled by H-ROTS.
- Retains visible surrounding document text, input order, document IDs and metadata values.
- Synchronous and asynchronous document transformation.
- CPU-only preprocessing; no LLM calls, embedding service, GPU or model training required.

## Installation

Python 3.10 or newer. Install from GitHub while the integration is in initial development:

```bash
python -m pip install "langchain-h-rots @ git+https://github.com/hallymgitoslab/langchain-h-rots.git"
```

After the package is published to PyPI, it can be installed with:

```bash
python -m pip install langchain-h-rots
```

The `h-rots` and `langchain-core` dependencies are installed automatically.

## Quick start

```python
from langchain_core.documents import Document
from langchain_h_rots import HROTSTransformer

html = """
<h1>Admissions report</h1>
<table>
  <thead>
    <tr><th rowspan="2">Department</th><th colspan="2">2026</th></tr>
    <tr><th>Applications</th><th>Admissions</th></tr>
  </thead>
  <tbody>
    <tr><th>Computer Science</th><td>120</td><td>40</td></tr>
    <tr><th>Mathematics</th><td>90</td><td>30</td></tr>
  </tbody>
</table>
"""

docs = [
    Document(id="report-1", page_content=html,
             metadata={"source": "admissions.html"})
]
transformer = HROTSTransformer(mode="fullpath")
processed_docs = transformer.transform_documents(docs)

print(processed_docs[0].page_content)
```

Use `mode="compact"` for shared-prefix serialization. In asynchronous applications:

```python
processed_docs = await transformer.atransform_documents(docs)
```

## RAG pipeline

```mermaid
flowchart LR
    A[HTML documents] --> B[HROTSTransformer]
    B --> C[Text splitting]
    C --> D[Embedding and vector store]
    D --> E[Retrieval and generation]
```

Apply the transformer **before** HTML tables are flattened or split into chunks. For example, given an existing LangChain vector store:

```python
# Install langchain-text-splitters separately if needed.
from langchain_text_splitters import RecursiveCharacterTextSplitter

processed_docs = transformer.transform_documents(docs)
chunks = RecursiveCharacterTextSplitter(
    chunk_size=1200, chunk_overlap=150
).split_documents(processed_docs)

# Optional: use your configured vector store and embedding model.
vectorstore.add_documents(chunks)
```

Choose chunk boundaries with care to avoid splitting semantic records. The integration does not configure an embedding model, vector store or retriever.

## Behavior and limitations

| API | Behavior |
| --- | --- |
| `HROTSTransformer(mode="fullpath")` | Explicit hierarchical semantic paths |
| `HROTSTransformer(mode="compact")` | Shared-prefix semantic serialization |
| `transform_documents(documents)` | Synchronous transformation |
| `atransform_documents(documents)` | Transformation in a worker thread |

One output document is returned per input, in order. Documents without tables pass through unchanged. HTML documents with tables are converted to plain text, not reconstructed HTML; exact source whitespace and markup are not preserved. Metadata is shallow-copied for transformed documents. Empty semantic output falls back to visible table text. Conversion exceptions propagate rather than silently dropping a table.

H-ROTS infers table structures heuristically. Ambiguous structures may require manual review. Compact output embedded in a larger document is not a standalone decodable stream; use upstream `parse`, `serialize` and `decode` for supported semantic-record round trips. No retrieval accuracy or token savings are guaranteed. Input HTML must be provided by the caller; PDF parsing, OCR, remote fetching and general table reasoning are out of scope. Apply appropriate size and resource limits to untrusted inputs.

This is an independently maintained integration, not a claim of endorsement or official listing by LangChain.

## Development

```bash
python -m pip install -e ".[test]"
python -m pytest
python -m build
python -m twine check dist/*
```

See [release instructions](docs/releasing.md).

## Links

- [H-ROTS source and API](https://github.com/hallymgitoslab/H-ROTS)
- [H-ROTS on PyPI](https://pypi.org/project/h-rots/)
- [LangChain document transformer interface](https://reference.langchain.com/python/langchain-core/documents/transformers/BaseDocumentTransformer)
- [Integration issue tracker](https://github.com/hallymgitoslab/langchain-h-rots/issues)

Licensed under Apache-2.0. H-ROTS remains a separate dependency; its core implementation is not duplicated here.

## Version 0.1.1

Requires H-ROTS 0.1.3 or later (within the 0.1 series) for improved local header transitions in tables with inherited rowspans. The transformer API and document metadata behavior are unchanged.

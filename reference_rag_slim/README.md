# reference-rag-slim

The core of [reference-rag](https://github.com/Kyle1708/reference-rag), agentic RAG on LanceDB, Pydantic AI and Docling, with every heavy dependency an optional extra.

Most users want [`reference-rag`](https://pypi.org/project/reference-rag/), which is this package with Docling, the VoyageAI and Cohere embedders, every reranker and the terminal UI.

## Installation

Python 3.12 or newer.

```bash
uv sync --locked --no-dev --package reference-rag-slim
uv sync --locked --no-dev --package reference-rag-slim --extra docling          # PDF, DOCX, PPTX, XLSX, HTML, EPUB, LaTeX, email and image conversion
uv sync --locked --no-dev --package reference-rag-slim --extra docling --extra anthropic --extra cross-encoder
```

The core includes OpenAI and Ollama support, the MCP server and Logfire. Without `docling`, documents can be converted through docling-serve.

Extras: `docling`, `tui`, `voyageai`, `cohere`, `zeroentropy`, `cross-encoder`, `jina`, `s3`, `ingester`, and one per model provider: `anthropic`, `google`, `groq`, `mistral`, `bedrock`, `vertexai`. Ollama and any OpenAI-compatible endpoint need none. [Installation](https://github.com/Kyle1708/reference-rag/blob/main/docs/installation.md) lists what each provides.

## Documentation

Quick start, CLI, Python API and MCP setup: [reference-rag documentation](https://github.com/Kyle1708/reference-rag/blob/main/docs/index.md).

# Installation

reference-rag needs Python 3.12 or newer. The default configuration runs its embedding and answering models through [Ollama](https://ollama.com/).

## Packages

reference-rag ships as two packages:

```bash
git clone https://github.com/Kyle1708/reference-rag.git
cd reference-rag
uv sync --locked --no-dev          # full
uv sync --locked --no-dev --package reference-rag-slim  # core only
```

`reference-rag` is `reference-rag-slim` with the `docling`, `voyageai`, `cohere`, `zeroentropy`, `cross-encoder`, `jina` and `tui` extras. It defines four extras of its own, `tui`, `s3`, `cross-encoder` and `ingester`:

```bash
uv sync --locked --no-dev --extra ingester   # the reference-rag-ingester service
uv sync --locked --no-dev --extra s3         # S3 and object storage
```

The model-provider extras exist only on `reference-rag-slim`. With the full package, install them beside it:

```bash
uv pip install './reference_rag_slim[anthropic]'
```

## Extras

Every extra `reference-rag-slim` defines:

| Extra | Provides | In `reference-rag` |
|---|---|---|
| `docling` | PDF, DOCX, PPTX, XLSX, HTML, EPUB, LaTeX, email and images, converted locally | yes |
| `tui` | Terminal UI for `chat` and `inspect` | yes |
| `voyageai` | VoyageAI embeddings | yes |
| `cohere` | Cohere embeddings and reranking | yes |
| `zeroentropy` | Zero Entropy reranking | yes |
| `cross-encoder` | Local reranking and embeddings via sentence-transformers | yes |
| `jina` | Local Jina reranking (`provider: jina-local`) | yes |
| `s3` | S3 and object-storage access | no |
| `ingester` | The `reference-rag-ingester` service (also pulls `s3`) | no |
| `anthropic` | Anthropic Claude models | no |
| `google` | Google Gemini models | no |
| `groq` | Groq models | no |
| `mistral` | Mistral models | no |
| `bedrock` | AWS Bedrock models | no |
| `vertexai` | Google Vertex AI models | no |

These providers need no extra: Ollama, OpenAI and any OpenAI-compatible server (vLLM, LM Studio, sglang), OpenRouter, and Jina reranking through its HTTP API (`provider: jina`). [Providers](configuration/providers.md) covers configuring each.

Without the `docling` extra, `reference-rag-slim` can convert through [docling-serve](remote-processing.md) instead.

## Pre-download models

```bash
reference-rag download-models
```

fetches, ahead of first use:

- Docling models for document processing
- The HuggingFace tokenizer for chunking
- A sentence-transformers embedder, and a cross-encoder or local Jina reranker, when configured
- Every Ollama model the configuration uses: embeddings, QA and reranking, the title model when `processing.auto_title` is on, and the picture-description model when `processing.pictures` is `description`

## Docker

The slim image is built locally, with the `ingester` extra and without `docling`, for use with docling-serve:

```bash
docker build -f docker/Dockerfile.slim -t reference-rag-slim .
```

`examples/docker/docker-compose.yml` runs it with docling-serve, the ingester and the MCP server.

The full image, which converts in-process, is built locally:

```bash
docker build -f docker/Dockerfile -t reference-rag .
docker run -p 127.0.0.1:8001:8001 \
  -v /path/to/reference-rag.yaml:/app/reference-rag.yaml \
  -v /path/to/data:/data \
  reference-rag
```

Both images run the read-only MCP server on port 8001 by default. The MCP server has no authentication: anyone who can reach port 8001 can search and read every document and run `execute_code`. `-p 127.0.0.1:8001:8001` publishes it to the host only. Put an authenticating proxy in front of it before publishing it beyond the host.

The mounted `reference-rag.yaml` must place the database under `/data`, through `storage.data_dir: /data` or `lancedb.databases` locations there, or the database is written inside the container rather than to the volume. `docker/README.md` covers running the [ingester](ingester/index.md) from the same image.

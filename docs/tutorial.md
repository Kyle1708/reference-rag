# Quickstart

Install reference-rag, index a document, and chat with it.

## Install

```bash
git clone https://github.com/Kyle1708/reference-rag.git
cd reference-rag
uv sync --locked --no-dev
# Activate .venv before running the commands below.
```

You also need [Ollama](https://ollama.com/) for the default embedding and answering models:

```bash
ollama pull qwen3-embedding:4b
ollama pull qwen3.8
```

!!! note "Using OpenAI instead"
    Drop this into a `reference-rag.yaml` next to where you'll run the CLI:

    ```yaml
    embeddings:
      model:
        provider: openai
        name: text-embedding-3-small
        vector_dim: 1536

    qa:
      model:
        provider: openai
        name: gpt-4o-mini
    ```

    Then `export OPENAI_API_KEY="sk-..."` and continue with the rest of this page. Any provider Pydantic AI supports works the same way. See [Providers](configuration/providers.md).

## Initialize

```bash
reference-rag init
```

This creates a LanceDB database in your platform's user directory. Pass `--db` to a command that opens a database to use a different path:

```bash
reference-rag init --db /tmp/test.lancedb
```

## Add a document

Add a file, a URL, or a whole folder:

```bash
reference-rag add-src https://arxiv.org/pdf/2408.09134
reference-rag add-src ~/Documents/papers/
```

Or paste text inline:

```bash
reference-rag add "Yiorgis wrote reference-rag in 2025."
```

Each `add-src` call converts the file with Docling, splits it into chunks, embeds them, and writes everything to LanceDB. Run `reference-rag list` to see what you've added, `reference-rag info` for a database summary.

## Chat

```bash
reference-rag chat
```

Ask a question. The agent searches your documents, expands context around the hits, and answers with citations pointing back to the source page and section. Citations are expandable, with visual grounding so you can see the chunk highlighted on the original page. Follow-ups continue within the same session. Start a new session when you switch topics.

You can also ask a single question directly from the CLI without launching the TUI:

```bash
reference-rag ask "Who wrote reference-rag?"
```

## Where to go next

- [Chat](chat.md): sessions, citations, and the full TUI.
- [CLI reference](cli.md): every command.
- [Python API](python.md): use reference-rag in your own code.
- [Capabilities](capabilities/index.md): the native capability the client runs.
- [Tuning](tuning.md): better retrieval.
- [Configuration](configuration/index.md): every setting.

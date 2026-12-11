# reference-rag Docker Compose Example

Run reference-rag with docling-serve for remote document processing, continuous ingestion via `reference-rag-ingester`, and a read-only MCP server.

## Architecture

reference-rag allows one writing process per database, with any number of
readers, so the example runs the ingester and the MCP server as **two
separate containers** sharing the same data volume:

- **docling-serve-1** / **docling-serve-2**: two replicas of the
  conversion and chunking service. The ingester round-robins jobs across
  them, so conversions overlap and one restarting does not stall ingest.
  For more replicas, duplicate the service block and add its URL to
  `providers.docling_serve.base_url`.
- **reference-rag-ingester**: the one writer. Watches `/docs`, ingests new and
  changed files, queues retries, exposes the control plane on port 8765.
- **reference-rag**: read-only MCP server on port 8001.

Both reference-rag containers use a locally built slim image with the same config
file. Compose overrides the image's default command to give each its role.
The slim image has no Docling and converts through docling-serve.

## Quick Start

```bash
# Create required directories
mkdir -p data docs

# Create config file from example (required)
cp reference-rag.yaml.example reference-rag.yaml

# Build this checkout and start the services
docker compose up --build -d
```

Place documents in `docs/` for automatic indexing.

## Volume Mounts

| Host Path | Container Path | Mounted on | Purpose |
|-----------|----------------|------------|---------|
| `./data` | `/data` | both reference-rag containers | Persistent LanceDB + ingester queue |
| `./docs` | `/docs` | `reference-rag-ingester` only | Documents to ingest (watched by the FS source) |
| `./reference-rag.yaml` | `/app/reference-rag.yaml` | both reference-rag containers | Configuration file |

`reference-rag.yaml` must exist before `docker compose up`, or Docker creates a directory in its place. The example config sets the `root: /docs` of its one source under `ingester.databases` - this is the **container path**, not your host path. Documents placed in `./docs` on your host will appear at `/docs` inside the container.

## Usage

Files dropped into `./docs/` on the host are picked up by the ingester, through
filesystem events and a periodic sweep.

The `reference-rag` container runs in read-only mode, so use it for queries:

```bash
# List documents
docker compose exec reference-rag reference-rag list

# Search
docker compose exec reference-rag reference-rag search "your query"

# Ask questions
docker compose exec reference-rag reference-rag ask "What is reference-rag?"
```

Check ingester progress via its control plane:

```bash
source .env   # INGESTER_TOKEN
curl http://localhost:8765/health
curl -H "Authorization: Bearer $INGESTER_TOKEN" 'http://localhost:8765/jobs?status=queued'
curl -H "Authorization: Bearer $INGESTER_TOKEN" http://localhost:8765/dlq
```

## Ports

- `5001` - docling-serve replica 1 API (with UI enabled, debug only)
- `5002` - docling-serve replica 2 API (the container listens on 5001)
- `8001` - MCP server (read-only)
- `8765` - ingester control plane (`/health`, `/jobs`, `/sources`, `/dlq`)

docling-serve and the MCP server are published on `127.0.0.1` only. The MCP server has no authentication: anyone who can reach port 8001 can search and read every document and run `execute_code`. Put an authenticating proxy in front of it before publishing it beyond the host.

## Configuration

The setup uses `reference-rag-slim` image configured to use docling-serve for document processing:

```yaml
processing:
  converter: docling-serve
  chunker: docling-serve

providers:
  docling_serve:
    base_url:
      - http://docling-serve-1:5001
      - http://docling-serve-2:5001
```

Edit `reference-rag.yaml` to configure providers, embeddings, and other settings. See the [Configuration documentation](https://github.com/Kyle1708/reference-rag/blob/main/docs/configuration/index.md) for all options.

For API keys (OpenAI, Anthropic, etc.), set them as environment variables:

```bash
export OPENAI_API_KEY=your-key-here
export ANTHROPIC_API_KEY=your-key-here
docker compose up --build -d
```

The ingester container binds the control plane to `0.0.0.0` so the host
port-mapping works. The example config requires a bearer token via
`INGESTER_TOKEN`. Both reference-rag containers load that config and fail to start
without it, so set it in `.env` (gitignored) alongside the API keys before
bringing the stack up:

```bash
echo "INGESTER_TOKEN=$(openssl rand -hex 32)" >> .env
```

### Using a database server for the queue

By default the queue is a SQLite file on the `./data` volume. To run it on
Postgres instead, point `ingester.queue.dburi` at the server in
`reference-rag.yaml`:

```yaml
ingester:
  queue:
    dburi: postgresql+asyncpg://reference_rag:secret@postgres:5432/reference_rag
    namespace: reference-rag
```

A server queue needs a `namespace`, and the ingester never creates a server
queue's tables itself.

Add a Postgres service and wire the ingester to it with a
`docker-compose.override.yml` (auto-loaded by Compose):

```yaml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=reference_rag
      - POSTGRES_PASSWORD=secret
      - POSTGRES_DB=reference_rag
    volumes:
      - ./pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "reference_rag", "-d", "reference_rag"]
      interval: 5s
      timeout: 3s
      retries: 12
    restart: unless-stopped

  reference-rag-ingester:
    depends_on:
      postgres:
        condition: service_healthy
```

Create the tables once Postgres is up, then start the stack:

```bash
docker compose up --build -d postgres
docker compose run --rm reference-rag-ingester reference-rag-ingester --config /app/reference-rag.yaml queue init
docker compose up --build -d
```

Several ingesters can share one Postgres queue, each under its own
namespace. Each still writes databases of its own: the one-writer rule is
reference-rag's and holds on every store, LanceDB Cloud included.

## Documentation

- [Remote Processing](https://github.com/Kyle1708/reference-rag/blob/main/docs/remote-processing.md)
- [Configuration](https://github.com/Kyle1708/reference-rag/blob/main/docs/configuration/index.md)
- [CLI Commands](https://github.com/Kyle1708/reference-rag/blob/main/docs/cli.md)
- [MCP Server](https://github.com/Kyle1708/reference-rag/blob/main/docs/mcp.md)

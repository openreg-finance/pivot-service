# pivot-service

Pivot/OLAP query service: a FastAPI + DuckDB API over parquet datasets (local
or S3) that returns windowed row/column **tuples** and **cells**, picklists,
schemas and exports. The client renders only the visible window; the server
does the pivoting.

It is the backend for the pivot components in the Meridian risk kit, see
[openreg-finance/meridian-risk-kit#2](https://github.com/openreg-finance/meridian-risk-kit/issues/2).
It was extracted, with history, from the QueryService in the
[tomanizer/huey](https://github.com/tomanizer/huey) fork of
[Huey](https://github.com/rpbouman/huey) (MIT, © Roland Bouman); see [NOTICE](NOTICE).

## Documentation

- [API reference](docs/server/api-reference.md)
- [Configuration reference](docs/server/configuration-reference.md) (all `QUERYSERVICE_*` settings)
- [Troubleshooting](docs/server/troubleshooting.md)
- [Operational runbook](docs/server-operational-runbook.md)
- [Architecture](docs/huey-large-scale-olap-architecture.md) and [code walkthrough](server/docs/architecture.md)
- OpenAPI spec: [`openapi.json`](openapi.json) (also served live at `/api/v1/openapi.json`, with Swagger UI at `/api/v1/docs`)

## Run locally

Requires Python 3.11+. Run all commands from the repo root (the package is
imported as `server`).

With uv:

```bash
uv venv .venv
uv pip install --python .venv -r server/requirements.txt
.venv/bin/uvicorn server.main:app --host 0.0.0.0 --port 8000
```

Or with the standard library venv:

```bash
python3 -m venv .venv
.venv/bin/pip install -r server/requirements.txt
.venv/bin/uvicorn server.main:app --host 0.0.0.0 --port 8000
```

Export jobs are stored under `/data/exports` by default (the Docker volume).
If that path is not writable on your machine, startup fails with
`Read-only file system: '/data'`; point it somewhere local instead:

```bash
export QUERYSERVICE_EXPORT_OUTPUT_DIR=$PWD/data/exports
export QUERYSERVICE_EXPORT_DB_PATH=$PWD/data/exports/jobs.db
```

Smoke check:

```bash
curl http://localhost:8000/health/liveness
curl http://localhost:8000/api/v1/datasets
```

Datasets are defined in [`server/datasets_config/datasets.yaml`](server/datasets_config/datasets.yaml)
(override with `QUERYSERVICE_DATASETS_CONFIG_PATH`).

## Docker

```bash
docker compose up --build          # serves on http://localhost:8002
curl http://localhost:8002/health/liveness
```

Or build and run the image directly:

```bash
docker build -f server/Dockerfile -t pivot-service .
docker run --rm -p 8000:8000 pivot-service
```

## Development

```bash
uv pip install --python .venv ruff mypy types-PyYAML

PYTHONPATH=. .venv/bin/pytest server/tests -q   # tests
.venv/bin/ruff check server scripts            # lint
.venv/bin/ruff format --check server scripts   # formatting
.venv/bin/mypy server                          # types
.venv/bin/python scripts/export_openapi.py     # regenerate openapi.json
```

CI runs all of the above, checks that the committed `openapi.json` matches the
app (regenerate and commit it with any API change), builds the Docker image and
smoke-tests `/health/liveness`, and scans the history with gitleaks.

Lint and type baselines: files that were not `ruff format`-clean at extraction
time are listed under `[format] exclude` in [`.ruff.toml`](.ruff.toml), and
modules with existing mypy errors are listed with `ignore_errors` in
[`mypy.ini`](mypy.ini). New code is fully checked. Remove entries as files are
cleaned up.

## Repository layout

| Path | Contents |
|---|---|
| `server/` | FastAPI app, DuckDB engine, routers, tests (`server/tests`) |
| `docs/` | API, configuration, operations and architecture docs |
| `scripts/` | OpenAPI export, load testing and benchmark runners |
| `clients/ts/` | Placeholder for `@openreg-finance/pivot-provider-http` |
| `openapi.json` | Generated OpenAPI spec (source of truth for the wire format) |

## Provenance

Extracted from `tomanizer/huey` branch `dev` at
`d2fc0b108d551eab7bb7240eb20e65fff0157237` with `git filter-repo`, keeping:
`server/`, `docs/server/`, `docs/huey-large-scale-olap-architecture.md`,
`docs/backend-load-testing.md`, `docs/backend-performance-benchmarks.md`,
`docs/server-operational-runbook.md`, the backend scripts in `scripts/`,
`docker-compose.yml`, `LICENSE`, `.ruff.toml` and the backend CI workflows.

## License

MIT, see [LICENSE](LICENSE) and [NOTICE](NOTICE).

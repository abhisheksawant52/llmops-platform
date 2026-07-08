# LLMOps Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/llmops-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/llmops-platform/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688.svg)](https://fastapi.tiangolo.com/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

An operations platform for large language model workloads — prompt management,
evaluation, controlled deployment, and runtime monitoring — exposed as a single
FastAPI service and shipped with Helm and Terraform assets.

## Overview

Teams shipping LLM features quickly accumulate the same operational needs:
somewhere to version prompts, a repeatable way to score outputs, a safe path to
promote a prompt/model change to production, and visibility into latency, cost,
and quality once it is live. `llmops-platform` collects these concerns into one
coherent service so they can be automated and audited rather than managed ad hoc.

It is aimed at ML platform and MLOps engineers who want a lightweight,
self-hostable control plane for the LLM lifecycle. The service is intentionally
storage-agnostic: the in-memory implementations of the registry, deployment
manager, and metrics collector expose the same API a production backend
(S3 + a database) would, so the scaffold runs and tests without external
dependencies.

External LLM provider calls are stubbed in this scaffold — the focus is the
operational surface (APIs, packaging, deployment), not a specific model vendor.

## Architecture

```mermaid
flowchart LR
    Client[Client / CI] -->|HTTP| API[FastAPI app]
    subgraph Service
        API --> Prompts[Prompt registry]
        API --> Eval[Evaluation harness]
        API --> Deploy[Deployment manager]
        API --> Metrics[Metrics collector]
    end
    Prompts --> S3[(S3 prompt/artifact store)]
    Deploy --> LLM[LLM provider]
    Eval --> LLM
    Metrics --> Obs[(Observability backend)]
    API -->|/health /ready| K8s[Kubernetes probes]
```

Components:

- **FastAPI app** (`llmops.main`) — routers plus `/health` and `/ready` probes.
- **Prompt registry** (`llmops.prompts`) — immutable, versioned prompt store.
- **Evaluation harness** (`llmops.evaluation`) — pluggable scoring metrics.
- **Deployment manager** (`llmops.deployment`) — promotion and rollback per env.
- **Metrics collector** (`llmops.monitoring`) — latency, cost, and quality.

## Features

- Versioned prompt registry with checksums and immutable history.
- Evaluation harness with exact-match and token-overlap metrics, extensible via
  a simple `Metric` protocol.
- Deployment manager with per-environment promotion and one-step rollback.
- Monitoring collector computing average/p95 latency, token cost, and quality.
- Clean REST API for prompts, evaluations, and deployments.
- Production-ready packaging: multi-stage non-root Dockerfile, Helm chart, and
  Terraform for ECR + S3 (+ optional RDS).

## Tech Stack

Python 3.11+ · FastAPI · Uvicorn · Pydantic v2 · pydantic-settings · httpx ·
pytest · ruff · black · Docker · Helm · Terraform (AWS) · GitHub Actions

## Getting Started

### Prerequisites

- Python 3.11 or newer
- `make` (optional, for convenience targets)
- Docker, Helm, and Terraform (only for the respective build/deploy targets)

### Install

```bash
python -m venv .venv && source .venv/bin/activate
make install            # pip install -e ".[dev]"
```

### Configuration

Copy `.env.example` to `.env` and adjust as needed (see [Configuration](#configuration)).

### Run

```bash
uvicorn llmops.main:app --reload --port 8000
# Probes
curl http://localhost:8000/health
curl http://localhost:8000/ready
# Interactive API docs
# open http://localhost:8000/docs
```

### Test and lint

```bash
make test
make lint
```

## Project Structure

```
.
├── src/llmops/              # FastAPI application package
│   ├── main.py              # app factory + /health, /ready
│   ├── config.py            # pydantic-settings configuration
│   ├── logging_config.py    # structured logging
│   ├── prompts.py           # versioned prompt registry
│   ├── evaluation.py        # evaluation harness + metrics
│   ├── deployment.py        # deployment manager
│   ├── monitoring.py        # metrics collector
│   └── api/                 # routers: prompts, evaluations, deployments
├── tests/                   # pytest suite (health + unit)
├── helm/llmops/             # Helm chart (port 8000)
├── terraform/               # AWS infra: ECR + S3 (+ optional RDS)
│   ├── modules/llmops_infra/
│   └── environments/{dev,prod}/
├── docs/runbook.md          # operations runbook
├── architecture/            # architecture notes + diagram
├── Dockerfile               # multi-stage, non-root, HEALTHCHECK
└── .github/workflows/ci.yml # CI pipeline
```

## Configuration

All variables are prefixed with `LLMOPS_` and may be supplied via environment
or a `.env` file. See [`.env.example`](.env.example).

| Variable                             | Default                     | Description                      |
| ------------------------------------ | --------------------------- | -------------------------------- |
| `LLMOPS_ENVIRONMENT`                 | `development`               | Deployment environment name.     |
| `LLMOPS_LOG_LEVEL`                   | `INFO`                      | Root logging level.              |
| `LLMOPS_HOST`                        | `0.0.0.0`                   | Bind address.                    |
| `LLMOPS_PORT`                        | `8000`                      | Bind port.                       |
| `LLMOPS_LLM_PROVIDER`                | `openai`                    | Default LLM provider id.         |
| `LLMOPS_LLM_API_BASE`                | `https://api.openai.com/v1` | LLM provider base URL.           |
| `LLMOPS_LLM_API_KEY`                 | _(empty)_                   | LLM provider API key.            |
| `LLMOPS_LLM_REQUEST_TIMEOUT_SECONDS` | `30`                        | Outbound LLM request timeout.    |
| `LLMOPS_PROMPT_STORE_BUCKET`         | `llmops-prompt-store`       | Object-store bucket for prompts. |

## Deployment

### Container

```bash
make docker-build       # docker build -t ghcr.io/abhisheksawant52/llmops-platform:0.1.0 .
```

The image runs as a non-root user and defines a `HEALTHCHECK` against `/health`.

### Kubernetes (Helm)

```bash
helm lint helm/llmops
helm upgrade --install llmops helm/llmops \
  --set image.tag=0.1.0 --set ingress.enabled=true
```

The chart exposes the service on port `8000` and includes Deployment, Service,
Ingress, HPA, ServiceAccount, ConfigMap, and a Secret placeholder (supply real
secrets via CI/CD or an external secrets operator).

### Infrastructure (Terraform)

```bash
cd terraform
terraform init -backend-config=environments/dev/backend.hcl
terraform plan -var-file=environments/dev/dev.tfvars
```

Provisions an ECR repository, a versioned/encrypted S3 prompt store, and an
optional metadata RDS instance (enabled in `prod`).

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).

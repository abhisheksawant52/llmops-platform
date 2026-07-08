# Architecture — llmops-platform

The platform is a single FastAPI service that manages the operational lifecycle
of large language model workloads: prompt versioning, offline/online
evaluation, controlled deployment, and runtime monitoring.

## Request flow

```mermaid
flowchart LR
    Client[Client / CI] -->|HTTP| API[FastAPI app]
    API --> Prompts[Prompt registry]
    API --> Eval[Evaluation harness]
    API --> Deploy[Deployment manager]
    Prompts --> Store[(S3 prompt/artifact store)]
    Deploy --> Provider[LLM provider]
    Eval --> Provider
    API --> Metrics[Metrics collector]
    Metrics --> Obs[(Observability backend)]
```

## Components

- **FastAPI app** (`llmops.main`) — wires routers and exposes `/health` and
  `/ready` probes.
- **Prompt registry** (`llmops.prompts`) — immutable, versioned prompt store.
- **Evaluation harness** (`llmops.evaluation`) — runs pluggable metrics over
  prediction/reference datasets.
- **Deployment manager** (`llmops.deployment`) — promotes and rolls back
  prompt/model pairs per environment.
- **Metrics collector** (`llmops.monitoring`) — aggregates latency, token cost,
  and quality signals.

## Infrastructure

- **ECR** hosts the container image built from the multi-stage `Dockerfile`.
- **S3** provides versioned, encrypted storage for prompts and artifacts.
- **RDS (optional)** stores prompt/evaluation/deployment metadata in production.
- **Kubernetes** runs the service via the `helm/llmops` chart (Deployment,
  Service, Ingress, HPA, ServiceAccount, ConfigMap, Secret).

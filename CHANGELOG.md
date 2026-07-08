# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- FastAPI service with `/health` and `/ready` probes.
- Prompt registry with immutable versioning.
- Evaluation harness with exact-match and token-overlap metrics.
- Deployment manager with promotion and rollback.
- Monitoring collector for latency, cost, and quality metrics.
- REST API routers for prompts, evaluations, and deployments.
- Multi-stage, non-root Dockerfile with a `/health` HEALTHCHECK.
- Helm chart (`helm/llmops`) with deployment, service, ingress, HPA,
  service account, config map, and secret placeholder.
- Terraform module provisioning ECR, an S3 prompt/artifact store, and an
  optional metadata RDS instance, with dev and prod environments.
- CI pipeline: Python lint/test, Docker build, Terraform validate, and Helm lint.
- Open-source hygiene: LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT,
  issue/PR templates, CODEOWNERS, and Dependabot.

[0.1.0]: https://github.com/abhisheksawant52/llmops-platform/releases/tag/v0.1.0

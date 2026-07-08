# Operations Runbook

Operational procedures for the llmops-platform service.

## Health and readiness

- Liveness: `GET /health` returns `{"status": "ok"}`. Kubernetes restarts the
  pod on repeated failures.
- Readiness: `GET /ready` returns `{"status": "ready"}`. Traffic is only routed
  to ready pods.

## Common tasks

### Register a new prompt version

```bash
curl -X POST http://localhost:8000/prompts \
  -H 'content-type: application/json' \
  -d '{"name": "summarize", "body": "Summarize: {text}"}'
```

### Run an evaluation

```bash
curl -X POST http://localhost:8000/evaluations/run \
  -H 'content-type: application/json' \
  -d '{"cases": [{"prediction": "hi", "reference": "hi"}]}'
```

### Promote or roll back a deployment

```bash
# Promote
curl -X POST http://localhost:8000/deployments \
  -H 'content-type: application/json' \
  -d '{"environment": "prod", "prompt_name": "summarize", "prompt_version": 2, "model": "gpt-4o"}'

# Roll back
curl -X POST http://localhost:8000/deployments/prod/rollback
```

## Incident response

1. Check pod status: `kubectl get pods -l app.kubernetes.io/name=llmops`.
2. Inspect logs: `kubectl logs deploy/<release>-llmops`.
3. If a bad prompt/model was promoted, roll back via the deployments API.
4. Review the monitoring snapshot for latency, cost, and quality regressions.

## Scaling

The HorizontalPodAutoscaler scales between `autoscaling.minReplicas` and
`autoscaling.maxReplicas` based on CPU utilization. Tune thresholds in
`helm/llmops/values.yaml`.

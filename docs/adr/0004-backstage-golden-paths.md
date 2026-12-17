# ADR 0004: Backstage portal with golden-path templates

## Status
Accepted

## Context
Developers should get a production-ready service without learning the whole platform: a repo, a pipeline, manifests, health, metrics and a catalog entry, consistent across teams.

## Decision
Backstage is the portal. A golden-path scaffolder template takes a name and a type (web, api, worker) and generates a repo with the service code, a Dockerfile, Kubernetes manifests, an OIDC deploy pipeline, an ArgoCD Application and a catalog entry, then registers it. The catalog is the source of truth for what exists and who owns it.

## Consequences
- A new service is minutes of filling a form, not days of copying another team's repo.
- Every service starts observable and on the same delivery path.
- Standards change in one template, not in every repo at once.

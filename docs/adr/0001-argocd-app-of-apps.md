# ADR 0001: ArgoCD app-of-apps for delivery

## Status
Accepted

## Context
Every platform addon and every service must be declared in git and reconciled continuously, so the cluster state always matches a commit and drift is corrected on its own. A pull model (the cluster reconciles itself) avoids handing CI broad cluster credentials.

## Decision
ArgoCD with an app-of-apps root. One root Application owns `platform/argocd/apps`, which holds a child Application per addon and per service. Auto-sync with self-heal and prune. Two AppProjects separate platform controllers from application services, so a service cannot change cluster-wide addons.

## Consequences
- The commit is the deploy. CI pushes an image and bumps a tag; ArgoCD does the apply.
- CI needs no cluster write role, only ECR push.
- Adding a service is one Application file; removing it is a delete, and prune cleans up.

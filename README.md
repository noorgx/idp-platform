# Internal developer platform

Push code, get a running, monitored service on Kubernetes. A developer picks a template in the portal and gets a repo, a pipeline, manifests, health, metrics and a catalog entry. The commit is the deploy; ArgoCD keeps the cluster matching git.

Showcase project. Numbers below are measured on this repo, not client results.

## The loop

1. **Scaffold.** Backstage golden-path template (web, api, worker) generates a repo: service code, Dockerfile, Kubernetes manifests, OIDC deploy pipeline, ArgoCD Application, catalog entry.
2. **Build.** GitHub Actions assumes an AWS role via OIDC (no stored keys), builds the image, pushes to ECR.
3. **Deliver.** ArgoCD app-of-apps reconciles the manifests into EKS, auto-sync with self-heal and prune.
4. **Run.** Karpenter provisions a right-sized node; the service starts with health probes and a Prometheus scrape annotation.
5. **Observe and cost.** Prometheus, Grafana, Loki, Tempo for signals; Kubecost for spend per team.

## What is in the repo

| Area | Contents |
|---|---|
| `terraform/modules` | network (VPC), cluster (EKS + Karpenter), platform (GitHub OIDC, External Secrets IRSA, ECR) |
| `live` | Terragrunt per environment: remote state + provider generated once, dependencies wired between units |
| `platform/argocd` | app-of-apps root, two AppProjects, one Application per addon and per service |
| `platform/addons` | kube-prometheus-stack, Loki, Tempo, External Secrets, Kubecost (Helm, via ArgoCD) |
| `templates/golden-path` | Backstage scaffolder template + skeleton |
| `services/*` | three sample services (web, api, worker): code, Dockerfile, kustomize manifests |
| `backstage` | portal config and catalog |
| `.github/workflows` | repo CI (validate) and OIDC deploy |

## Verified

Terraform, all three modules: `terraform validate` passes (AWS provider, EKS and Karpenter community modules). Terragrunt live HCL: `hclfmt` clean.

GitOps loop on a local kind cluster (stands in for EKS):

- ArgoCD installed; the three services synced from this repo as Applications.
- Result: 3 Applications Synced + Healthy, 6 pods Running (2 replicas each), services answer `/healthz`.
- (numbers and screenshots filled by `scripts/verify-kind.sh`, in `docs/verification.md` and `docs/screenshots/`)

Cloud-only pieces (Control Tower, EKS, Karpenter, IRSA, Kubecost) are validated IaC plus a deploy runbook; see ADR 0006.

## Run it

Cloud (needs an AWS account):

```bash
cd live/dev/network  && terragrunt apply
cd ../cluster        && terragrunt apply
cd ../platform       && terragrunt apply
aws eks update-kubeconfig --name idp-dev
kubectl apply -f platform/argocd/install        # ArgoCD
kubectl apply -f platform/argocd/projects.yaml
kubectl apply -f platform/argocd/root.yaml      # app-of-apps takes over
```

Local verification (needs Docker, kind, kubectl):

```bash
bash scripts/verify-kind.sh      # kind up, ArgoCD, sync the services, assert Healthy
```

Backstage portal (needs Node):

```bash
# scaffold a new service from the golden path
npx @backstage/create-app   # then point its catalog at backstage/catalog-info.yaml
```

## Decisions

`docs/adr/` (6): app-of-apps, Karpenter over fixed nodes, OIDC with no keys, Backstage golden paths, Terragrunt layout, kind verification. Diagrams in `docs/diagrams/` (9 pages, source `architecture.drawio`).

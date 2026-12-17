# Internal developer platform: push code, get a monitored service

Showcase project. A developer picks a template, gets a repo, a pipeline, manifests, health checks, metrics and a catalog entry; the commit is the deploy and ArgoCD keeps the cluster matching git.

- **Golden paths (Backstage):** a scaffolder template for a web app, API or worker, with a catalog entry.
- **Build (GitHub Actions + OIDC):** assumes an AWS role per repo, no stored keys, pushes to ECR.
- **Deliver (ArgoCD app-of-apps):** auto-sync, self-heal, prune; platform and service projects kept apart.
- **Run (EKS + Karpenter):** a small platform node group; Karpenter adds right-sized nodes on demand.
- **Observe and cost:** Prometheus, Grafana, Loki, Tempo; annotated pods are scraped with no config; Kubecost per team.
- **Infra (Terraform + Terragrunt):** network, cluster and platform units with shared state and provider.

![ArgoCD: all applications Synced and Healthy](docs/screenshots/01-argocd-applications.png)

## Results

Delivery loop measured on a local kind cluster standing in for EKS:

| What | Result |
|---|---|
| Applications reconciled from this GitHub repo | **4 of 4** Synced + Healthy (namespaces, svc-web, svc-api, svc-worker) |
| Pods running | **7** (api 3, web 2, worker 2), all answering `/healthz` |
| Manual drift (svc-web scaled to 0 with kubectl) | reverted by self-heal in **13 s** |
| Git-only change (svc-api 2 to 3 replicas) | commit to 3 available replicas in **15 s** (refresh trigger standing in for the GitHub webhook; ArgoCD polls every 180 s without one) |
| Monitoring through ArgoCD | kube-prometheus-stack 96.5.0 Synced + Healthy; **7 of 7** service pods scraped from annotations |
| Platform addons on current charts | 6 of 6 render with their values: External Secrets 2.15.0, Karpenter 1.15.5, kube-prometheus-stack 96.5.0, Loki 7.7.0, Tempo 1.24.4, Kubecost 2.9.7 |
| Infra as code | 3 Terraform modules validate; Terragrunt HCL `hclfmt` clean |

## What testing found

1. **Services could not deploy at all.** The service Applications used `CreateNamespace=true`, but the `services` project (correctly) forbids cluster-scoped objects, so ArgoCD rejected the Namespace and synced nothing. The platform project now owns namespaces; services only deploy into them.
2. **Every pod failed with CreateContainerConfigError.** The images ran as `USER node`, a name, so the kubelet could not prove `runAsNonRoot`. Dockerfiles and pod specs now use UID 1000, in the services and in the golden-path skeleton, so new services do not inherit the bug.
3. **Developers could not see their own pods or logs in ArgoCD.** The project whitelist hid ReplicaSets, Pods and Endpoints, so the tree stopped at the Deployment. The controller-owned kinds are now allowed in the service namespace only.
4. **The EKS module rejected the AWS provider.** terraform-aws-modules/eks 20.x caps the provider below 6.0; the cluster unit pins `>= 5.95, < 7.0` and resolves to 5.x.
5. **Pinned charts were years behind.** kube-prometheus-stack 66 against a current 96.5, External Secrets 0.12 against 2.15. Moved to current versions and proved each renders with `helm template`.
6. **Kubecost 2.9 refuses to install** without a cluster id and an S3 federated store. The bucket is in Terraform; the store config arrives through External Secrets.

## How it works

1. Backstage template: name + type in, repo out (code, Dockerfile, kustomize manifests, OIDC deploy workflow, `catalog-info.yaml`).
2. GitHub Actions assumes `idp-dev-gha-deploy` via OIDC (trust limited to named repos), builds, pushes to ECR.
3. ArgoCD root app owns `platform/argocd/apps`: one Application per addon (chart from its Helm repo, values from `platform/addons/`) and per service.
4. Sync waves: namespaces, then External Secrets and Karpenter, then secrets, then monitoring, then dashboards and Kubecost.
5. Pods annotated `prometheus.io/scrape` are scraped by a pod-discovery job; dashboards are ConfigMaps the Grafana sidecar loads.

## Screenshots

<!-- gallery:screenshots:start -->
12 screenshots from local runs (showcase, not client data).

<table>
<tr><td width="50%" valign="top"><a href="docs/screenshots/01-argocd-applications.png"><img src="docs/screenshots/01-argocd-applications.png" alt="ArgoCD: namespaces + 3 services Synced and Healthy, all sourced from this repo's main branch"></a><br><sub>ArgoCD: namespaces + 3 services Synced and Healthy, all sourced from this repo's main branch</sub></td><td width="50%" valign="top"><a href="docs/screenshots/02-argocd-svc-api-tree.png"><img src="docs/screenshots/02-argocd-svc-api-tree.png" alt="svc-api resource tree: Service, Deployment, 2 ReplicaSets (rev 1 and 2), 3 Pods after a git-only scale-up"></a><br><sub>svc-api resource tree: Service, Deployment, 2 ReplicaSets (rev 1 and 2), 3 Pods after a git-only scale-up</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/03-argocd-history-rollback.png"><img src="docs/screenshots/03-argocd-history-rollback.png" alt="Deploy history: each sync is a commit, initiated by the automated sync policy; any entry can be rolled back"></a><br><sub>Deploy history: each sync is a commit, initiated by the automated sync policy; any entry can be rolled back</sub></td><td width="50%" valign="top"><a href="docs/screenshots/04-svc-web.png"><img src="docs/screenshots/04-svc-web.png" alt="svc-web, the golden-path web app, served from the kind cluster"></a><br><sub>svc-web, the golden-path web app, served from the kind cluster</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/05-grafana-services.png"><img src="docs/screenshots/05-grafana-services.png" alt="Platform services dashboard (shipped as code): targets, replicas, API req/s under load, worker jobs/s, CPU and memory per pod"></a><br><sub>Platform services dashboard (shipped as code): targets, replicas, API req/s under load, worker jobs/s, CPU and memory per pod</sub></td><td width="50%" valign="top"><a href="docs/screenshots/06-prometheus-targets.png"><img src="docs/screenshots/06-prometheus-targets.png" alt="7 of 7 service pods scraped from their prometheus.io annotations, no per-service config"></a><br><sub>7 of 7 service pods scraped from their prometheus.io annotations, no per-service config</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/07-backstage-catalog.png"><img src="docs/screenshots/07-backstage-catalog.png" alt="Backstage catalog: the 3 services, their system, owner team and lifecycle, loaded from this repo"></a><br><sub>Backstage catalog: the 3 services, their system, owner team and lifecycle, loaded from this repo</sub></td><td width="50%" valign="top"><a href="docs/screenshots/08-backstage-create.png"><img src="docs/screenshots/08-backstage-create.png" alt="Create page: the golden-path template, owned by platform-team"></a><br><sub>Create page: the golden-path template, owned by platform-team</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/09-backstage-golden-path-form.png"><img src="docs/screenshots/09-backstage-golden-path-form.png" alt="Golden-path form: name, type and owner in; publishing writes the repo, CI workflow and catalog entry"></a><br><sub>Golden-path form: name, type and owner in; publishing writes the repo, CI workflow and catalog entry</sub></td><td width="50%" valign="top"><a href="docs/screenshots/10-backstage-review.png"><img src="docs/screenshots/10-backstage-review.png" alt="Review step before publishing: type, name, owner team and target repo"></a><br><sub>Review step before publishing: type, name, owner team and target repo</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/11-backstage-task-done.png"><img src="docs/screenshots/11-backstage-task-done.png" alt="Real run: skeleton fetched, private GitHub repo created (7 s), service registered in the catalog (1 s)"></a><br><sub>Real run: skeleton fetched, private GitHub repo created (7 s), service registered in the catalog (1 s)</sub></td><td width="50%" valign="top"><a href="docs/screenshots/12-backstage-new-service.png"><img src="docs/screenshots/12-backstage-new-service.png" alt="The new svc-billing in the catalog: owner, system and lifecycle from the generated catalog-info.yaml"></a><br><sub>The new svc-billing in the catalog: owner, system and lifecycle from the generated catalog-info.yaml</sub></td></tr>
</table>
<!-- gallery:screenshots:end -->

## Architecture

<!-- gallery:architecture:start -->
Nine draw.io diagrams; source in `docs/diagrams/architecture.drawio`. Click for full size.

<table>
<tr><td width="33%" valign="top"><a href="docs/diagrams/1-context.png"><img src="docs/diagrams/1-context.png" alt="1. System context"></a><br><sub>1. System context</sub></td><td width="33%" valign="top"><a href="docs/diagrams/2-containers.png"><img src="docs/diagrams/2-containers.png" alt="2. Containers"></a><br><sub>2. Containers</sub></td><td width="33%" valign="top"><a href="docs/diagrams/3-deployment.png"><img src="docs/diagrams/3-deployment.png" alt="3. Deployment (AWS)"></a><br><sub>3. Deployment (AWS)</sub></td></tr>
<tr><td width="33%" valign="top"><a href="docs/diagrams/4-data-flow.png"><img src="docs/diagrams/4-data-flow.png" alt="4. Golden path"></a><br><sub>4. Golden path</sub></td><td width="33%" valign="top"><a href="docs/diagrams/5-sequence.png"><img src="docs/diagrams/5-sequence.png" alt="5. Sequence: ship a change"></a><br><sub>5. Sequence: ship a change</sub></td><td width="33%" valign="top"><a href="docs/diagrams/6-use-cases.png"><img src="docs/diagrams/6-use-cases.png" alt="6. Use cases"></a><br><sub>6. Use cases</sub></td></tr>
<tr><td width="33%" valign="top"><a href="docs/diagrams/7-modules.png"><img src="docs/diagrams/7-modules.png" alt="7. Repository layout"></a><br><sub>7. Repository layout</sub></td><td width="33%" valign="top"><a href="docs/diagrams/8-data-model.png"><img src="docs/diagrams/8-data-model.png" alt="8. Catalog and delivery model"></a><br><sub>8. Catalog and delivery model</sub></td><td width="33%" valign="top"><a href="docs/diagrams/9-state-machines.png"><img src="docs/diagrams/9-state-machines.png" alt="9. State machines"></a><br><sub>9. State machines</sub></td></tr>
</table>
<!-- gallery:architecture:end -->

## Run it

Local proof (Docker, kind, kubectl, gh signed in):

```bash
bash scripts/verify-kind.sh   # kind, images, ArgoCD, services Synced + Healthy, monitoring, scrape count
```

Portal (Node 22+, Yarn 1 via `corepack enable`):

```bash
cd portal && yarn install && yarn start   # http://localhost:3000, guest sign-in
```

Cloud (AWS account):

```bash
cd live/dev/network && terragrunt apply
cd ../cluster       && terragrunt apply
cd ../platform      && terragrunt apply
aws eks update-kubeconfig --name idp-dev
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/v2.13.2/manifests/install.yaml
kubectl apply -f platform/argocd/projects.yaml -f platform/argocd/root.yaml
```

## Cloud version

`terraform/modules` + `live/dev` (Terragrunt): VPC across 3 AZs, EKS 1.33 with a 2-node platform group, Karpenter with pod identity, GitHub OIDC deploy role, External Secrets IRSA role, ECR repos, Kubecost bucket. About USD 350/month at on-demand eu-west-1 list prices for the sample services (EKS 73, platform nodes 156, one Karpenter node 78, NAT 35, ECR/S3/Secrets Manager 8); not deployed.

## Decisions

<!-- gallery:decisions:start -->
- [ADR 0001: ArgoCD app-of-apps for delivery](docs/adr/0001-argocd-app-of-apps.md)
- [ADR 0002: Karpenter instead of fixed node groups](docs/adr/0002-karpenter-not-fixed-nodes.md)
- [ADR 0003: GitHub Actions deploys with OIDC, no stored keys](docs/adr/0003-github-oidc-no-keys.md)
- [ADR 0004: Backstage portal with golden-path templates](docs/adr/0004-backstage-golden-paths.md)
- [ADR 0005: Terragrunt for environments and state](docs/adr/0005-terragrunt-layout.md)
- [ADR 0006: Verify the delivery loop on kind](docs/adr/0006-local-kind-verification.md)
<!-- gallery:decisions:end -->

## Limits

- Verified on kind, not EKS: Karpenter, IRSA, External Secrets with AWS, Loki, Tempo and Kubecost are validated (Terraform validate, `helm template`) but not run.
- Backstage runs locally (`portal/`, guest sign-in, GitHub token from `GITHUB_TOKEN`). A real template run created a private repo with 6 files and registered it in the catalog in about 8 s. The new repo's deploy workflow did not start (GitHub Actions billing), so the path from new repo to a running pod is proven only through the existing services on kind.
- Commit-to-deploy time used a manual refresh in place of a GitHub webhook.
- CI is committed but not run (GitHub Actions billing).

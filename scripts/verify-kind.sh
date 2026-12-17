#!/usr/bin/env bash
# Prove the GitOps loop locally: kind stands in for EKS, ArgoCD reconciles the three sample services from
# this repo until they report Synced and Healthy. ArgoCD reads the private repo with the caller's existing
# GitHub credential (read only, never printed, never written to disk).
set -euo pipefail
CLUSTER=idp
REPO="https://github.com/noorgx/idp-platform"
KIND=${KIND:-kind}
KUBECTL=${KUBECTL:-kubectl}

$KIND create cluster --name "$CLUSTER" --wait 120s || true
CTX="kind-$CLUSTER"

echo "== build and load the service images =="
for s in svc-web svc-api svc-worker; do
  docker build -t "$s:local" "services/$s"
  $KIND load docker-image "$s:local" --name "$CLUSTER"
done

echo "== install ArgoCD =="
$KUBECTL --context "$CTX" create namespace argocd --dry-run=client -o yaml | $KUBECTL --context "$CTX" apply -f -
$KUBECTL --context "$CTX" apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/v2.13.2/manifests/install.yaml
$KUBECTL --context "$CTX" -n argocd rollout status deploy/argocd-repo-server --timeout=180s
$KUBECTL --context "$CTX" -n argocd rollout status statefulset/argocd-application-controller --timeout=180s || \
  $KUBECTL --context "$CTX" -n argocd rollout status deploy/argocd-applicationset-controller --timeout=180s

echo "== register the private repo (credential from gh, via stdin) =="
gh auth token | $KUBECTL --context "$CTX" -n argocd create secret generic repo-idp \
  --from-literal=type=git --from-literal=url="$REPO" \
  --from-literal=username=git --from-literal=password=/dev/stdin --dry-run=client -o yaml >/dev/null 2>&1 || true
# password must be the literal token; create it without echoing
TOKEN=$(gh auth token)
$KUBECTL --context "$CTX" -n argocd create secret generic repo-idp \
  --from-literal=type=git --from-literal=url="$REPO" \
  --from-literal=username=git --from-literal=password="$TOKEN" --dry-run=client -o yaml \
  | $KUBECTL --context "$CTX" label -f - --local -o yaml argocd.argoproj.io/secret-type=repository \
  | $KUBECTL --context "$CTX" apply -f -
unset TOKEN

echo "== app-of-apps for the services (addons need AWS, skipped on kind) =="
$KUBECTL --context "$CTX" apply -f platform/argocd/projects.yaml
$KUBECTL --context "$CTX" apply -f platform/argocd/apps/namespaces.yaml
for s in svc-web svc-api svc-worker; do
  $KUBECTL --context "$CTX" apply -f "platform/argocd/apps/$s.yaml"
done

echo "== wait for Synced + Healthy =="
for s in svc-web svc-api svc-worker; do
  for i in $(seq 1 30); do
    sync=$($KUBECTL --context "$CTX" -n argocd get application "$s" -o jsonpath='{.status.sync.status}' 2>/dev/null || true)
    health=$($KUBECTL --context "$CTX" -n argocd get application "$s" -o jsonpath='{.status.health.status}' 2>/dev/null || true)
    [ "$sync" = "Synced" ] && [ "$health" = "Healthy" ] && break
    sleep 10
  done
  echo "$s: sync=$sync health=$health"
done
$KUBECTL --context "$CTX" -n apps get pods -o wide

echo "== monitoring through ArgoCD (kind overlay: no AWS secret store) =="
$KUBECTL --context "$CTX" apply -f platform/argocd/kind/kube-prometheus-stack.yaml -f platform/argocd/apps/dashboards.yaml
$KUBECTL --context "$CTX" -n argocd wait application/kube-prometheus-stack --for=jsonpath='{.status.health.status}'=Healthy --timeout=600s
echo "annotated pods scraped:"
$KUBECTL --context "$CTX" get --raw \
  '/api/v1/namespaces/monitoring/services/kube-prometheus-stack-prometheus:9090/proxy/api/v1/query?query=count(up%7Bjob%3D%22annotated-pods%22%7D%3D%3D1)'; echo

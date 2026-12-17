# ADR 0006: Verify the delivery loop on kind

## Status
Accepted

## Context
The AWS pieces (Control Tower, EKS, Karpenter, IRSA) need an account to run. The delivery loop itself (ArgoCD reconciling services from git into a cluster) does not, and it is the core the platform promises.

## Decision
A kind cluster stands in for EKS in local verification. ArgoCD is installed, the sample services are built and loaded, and ArgoCD syncs them from the repo until they report Synced and Healthy. Karpenter and the AWS-backed addons are validated as manifests and left to the EKS deployment.

## Consequences
- The GitOps loop is proven to run, not just to parse.
- Cloud-only components stay as validated IaC plus a deployment runbook.
- The same manifests run on kind and EKS; only the cluster endpoint changes.

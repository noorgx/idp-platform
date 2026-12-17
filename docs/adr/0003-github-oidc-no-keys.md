# ADR 0003: GitHub Actions deploys with OIDC, no stored keys

## Status
Accepted

## Context
CI must push images and read the cluster without long-lived AWS keys in GitHub secrets, which leak and rarely rotate.

## Decision
An IAM OIDC provider trusts `token.actions.githubusercontent.com`, and a deploy role is assumable only by this org's named repos (subject condition). The role can push to ECR and describe the cluster, nothing more. ArgoCD performs the apply, so CI never holds cluster write.

## Consequences
- No static cloud credentials anywhere in CI.
- Blast radius of a compromised workflow is ECR push, not cluster admin.
- Each service repo is listed in the trust policy; the template adds new repos to it.

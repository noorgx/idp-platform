# ADR 0005: Terragrunt for environments and state

## Status
Accepted

## Context
The infra splits into network, cluster and platform, each with its own state and dependencies, repeated per environment. Plain Terraform repeats backend and provider blocks and wires outputs by hand.

## Decision
Reusable modules under `terraform/modules`; a `live` tree with Terragrunt per environment and unit. The root `terragrunt.hcl` generates the S3 backend and the AWS provider once; each unit declares its dependencies and passes outputs through (`dependency` blocks with mock outputs for validation).

## Consequences
- One place for backend and provider; state keys derive from the path.
- Cluster reads the network's VPC and subnets; platform reads the cluster's OIDC provider, with no copy-paste.
- A second environment is a new `live` folder, not new modules.

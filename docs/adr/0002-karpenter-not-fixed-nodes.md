# ADR 0002: Karpenter instead of fixed node groups

## Status
Accepted

## Context
A platform hosts many services with uneven, changing demand. Fixed node groups either waste money at idle or run short under load, and right-sizing them by hand is the toil the platform exists to remove.

## Decision
One small managed node group runs only the platform controllers (ArgoCD, Karpenter, observability). Karpenter provisions right-sized nodes for every workload on demand and consolidates them when idle. Subnets and the node role carry `karpenter.sh/discovery` tags so Karpenter finds them.

## Consequences
- The cluster scales to the services deployed through it, not to a guessed fixed size.
- Idle capacity is consolidated away, which Kubecost reports per team.
- The platform node group stays small and predictable.

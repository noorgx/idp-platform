# EKS cluster plus Karpenter. A small managed node group runs only the platform controllers (Karpenter,
# ArgoCD, observability); Karpenter then provisions right-sized nodes for every workload on demand, so the
# cluster scales to the services deployed through the platform instead of a fixed node count.
terraform {
  required_version = ">= 1.9"
  required_providers {
    aws       = { source = "hashicorp/aws", version = ">= 5.95, < 7.0" }
    cloudinit = { source = "hashicorp/cloudinit", version = "~> 2.3" }
    null      = { source = "hashicorp/null", version = "~> 3.2" }
    time      = { source = "hashicorp/time", version = "~> 0.12" }
    tls       = { source = "hashicorp/tls", version = "~> 4.0" }
  }
}

variable "name" { type = string }
variable "k8s_version" {
  type    = string
  default = "1.33"
}
variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }

module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 20.0"

  cluster_name    = var.name
  cluster_version = var.k8s_version

  cluster_endpoint_public_access = true
  enable_cluster_creator_admin_permissions = true

  vpc_id     = var.vpc_id
  subnet_ids = var.private_subnet_ids

  # Only the platform controllers live here; everything else lands on Karpenter nodes.
  eks_managed_node_groups = {
    platform = {
      instance_types = ["m6i.large"]
      min_size       = 2
      max_size       = 4
      desired_size   = 2
      labels         = { "node-role" = "platform" }
    }
  }

  # Karpenter discovers this cluster and its nodes by tag.
  node_security_group_tags = {
    "karpenter.sh/discovery" = var.name
  }

  cluster_addons = {
    coredns                = {}
    kube-proxy             = {}
    vpc-cni                = {}
    eks-pod-identity-agent = {}
  }
}

module "karpenter" {
  source  = "terraform-aws-modules/eks/aws//modules/karpenter"
  version = "~> 20.0"

  cluster_name          = module.eks.cluster_name
  enable_v1_permissions = true
  namespace             = "karpenter"

  # Nodes Karpenter launches use this role; the controller uses pod identity.
  node_iam_role_use_name_prefix   = false
  node_iam_role_name              = "${var.name}-karpenter-node"
  create_pod_identity_association = true
}

output "cluster_name" { value = module.eks.cluster_name }
output "cluster_endpoint" { value = module.eks.cluster_endpoint }
output "oidc_provider_arn" { value = module.eks.oidc_provider_arn }
output "karpenter_queue_name" { value = module.karpenter.queue_name }
output "karpenter_node_iam_role_name" { value = module.karpenter.node_iam_role_name }

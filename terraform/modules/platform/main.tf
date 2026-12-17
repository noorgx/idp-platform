# Platform IAM: GitHub Actions deploys with OIDC (no long-lived keys), External Secrets reads from AWS
# Secrets Manager through a scoped role, and the sample services push images to ECR.
terraform {
  required_version = ">= 1.9"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}

variable "name" { type = string }
variable "github_org" {
  type    = string
  default = "noorgx"
}
variable "github_repos" {
  type    = list(string)
  default = ["idp-platform", "svc-web", "svc-api", "svc-worker"]
}
variable "oidc_provider_arn" { type = string }
variable "cluster_oidc_issuer_url" { type = string }

data "aws_caller_identity" "me" {}

# ---------- GitHub Actions OIDC ----------
resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["6938fd4d98bab03faadb97b34396831e3780aea1"]
}

data "aws_iam_policy_document" "gha_assume" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]
    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }
    condition {
      test     = "StringLike"
      variable = "token.actions.githubusercontent.com:sub"
      values   = [for r in var.github_repos : "repo:${var.github_org}/${r}:*"]
    }
  }
}

resource "aws_iam_role" "gha_deploy" {
  name               = "${var.name}-gha-deploy"
  assume_role_policy = data.aws_iam_policy_document.gha_assume.json
}

# Push to ECR and read the cluster for kubectl/argocd; ArgoCD does the apply, so no broad cluster write.
resource "aws_iam_role_policy" "gha_deploy" {
  name = "deploy"
  role = aws_iam_role.gha_deploy.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken", "ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
        Resource = "*"
      },
      {
        Effect   = "Allow"
        Action   = ["eks:DescribeCluster"]
        Resource = "*"
      },
    ]
  })
}

# ---------- External Secrets IRSA ----------
data "aws_iam_policy_document" "eso_assume" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]
    principals {
      type        = "Federated"
      identifiers = [var.oidc_provider_arn]
    }
    condition {
      test     = "StringEquals"
      variable = "${replace(var.cluster_oidc_issuer_url, "https://", "")}:sub"
      values   = ["system:serviceaccount:external-secrets:external-secrets"]
    }
  }
}

resource "aws_iam_role" "eso" {
  name               = "${var.name}-external-secrets"
  assume_role_policy = data.aws_iam_policy_document.eso_assume.json
}

resource "aws_iam_role_policy" "eso" {
  name = "read-secrets"
  role = aws_iam_role.eso.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"]
      Resource = "arn:aws:secretsmanager:*:${data.aws_caller_identity.me.account_id}:secret:${var.name}/*"
    }]
  })
}

# ---------- ECR for the sample services ----------
resource "aws_ecr_repository" "svc" {
  for_each             = toset(["svc-web", "svc-api", "svc-worker"])
  name                 = "${var.name}/${each.key}"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
}

output "gha_deploy_role_arn" { value = aws_iam_role.gha_deploy.arn }
output "external_secrets_role_arn" { value = aws_iam_role.eso.arn }
output "ecr_repository_urls" { value = { for k, r in aws_ecr_repository.svc : k => r.repository_url } }

# ---------- Kubecost federated store ----------
resource "aws_s3_bucket" "kubecost" {
  bucket_prefix = "${var.name}-kubecost-"
}
resource "aws_s3_bucket_public_access_block" "kubecost" {
  bucket                  = aws_s3_bucket.kubecost.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
output "kubecost_bucket" { value = aws_s3_bucket.kubecost.id }

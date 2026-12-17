include "root" {
  path = find_in_parent_folders("terragrunt.hcl")
}
terraform {
  source = "${get_repo_root()}/terraform/modules/platform"
}
dependency "cluster" {
  config_path = "../cluster"
  mock_outputs = {
    oidc_provider_arn       = "arn:aws:iam::000000000000:oidc-provider/mock"
    cluster_oidc_issuer_url = "https://oidc.eks.eu-west-1.amazonaws.com/id/MOCK"
  }
}
inputs = {
  name                    = "idp-dev"
  oidc_provider_arn       = dependency.cluster.outputs.oidc_provider_arn
  cluster_oidc_issuer_url = dependency.cluster.outputs.cluster_oidc_issuer_url
}

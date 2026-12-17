include "root" {
  path = find_in_parent_folders("terragrunt.hcl")
}
terraform {
  source = "${get_repo_root()}/terraform/modules/network"
}
inputs = {
  name = "idp-dev"
}

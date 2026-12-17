include "root" {
  path = find_in_parent_folders("terragrunt.hcl")
}
terraform {
  source = "${get_repo_root()}/terraform/modules/cluster"
}
dependency "network" {
  config_path = "../network"
  mock_outputs = {
    vpc_id             = "vpc-mock"
    private_subnet_ids = ["subnet-a", "subnet-b", "subnet-c"]
  }
}
inputs = {
  name               = "idp-dev"
  vpc_id             = dependency.network.outputs.vpc_id
  private_subnet_ids = dependency.network.outputs.private_subnet_ids
}

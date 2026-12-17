# Root Terragrunt config: shared remote state and a generated AWS provider for every unit. Each leaf
# terragrunt.hcl includes this, so state keys and the provider are defined once.
locals {
  env = read_terragrunt_config(find_in_parent_folders("env.hcl")).locals
}

remote_state {
  backend = "s3"
  generate = {
    path      = "backend.tf"
    if_exists = "overwrite_terragrunt"
  }
  config = {
    bucket         = "${local.env.name}-tfstate"
    key            = "${path_relative_to_include()}/terraform.tfstate"
    region         = local.env.region
    encrypt        = true
    dynamodb_table = "${local.env.name}-tflock"
  }
}

generate "provider" {
  path      = "provider.tf"
  if_exists = "overwrite_terragrunt"
  contents  = <<PROVIDER
provider "aws" {
  region = "${local.env.region}"
  default_tags {
    tags = {
      Platform = "${local.env.name}"
      ManagedBy = "terragrunt"
    }
  }
}
PROVIDER
}

inputs = {
  name = local.env.name
}

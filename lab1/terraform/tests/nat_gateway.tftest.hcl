mock_provider "aws" {}

variables {
  project_name        = "nt548-test"
  public_subnet_id    = "subnet-public1"
  internet_gateway_id = "igw-12345678"
}

run "nat_gateway_created_in_public_subnet" {
  command = plan

  module {
    source = "./modules/nat_gateway"
  }

  assert {
    condition     = aws_eip.nat.domain == "vpc"
    error_message = "NAT Elastic IP must use vpc domain."
  }

  assert {
    condition     = aws_nat_gateway.this.subnet_id == "subnet-public1"
    error_message = "NAT Gateway must be placed in the Public Subnet."
  }
}

run "nat_gateway_requires_igw" {
  command = plan

  variables {
    internet_gateway_id = ""
  }

  module {
    source = "./modules/nat_gateway"
  }

  expect_failures = [
    aws_nat_gateway.this
  ]
}

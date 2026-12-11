mock_provider "aws" {}

variables {
  project_name        = "nt548-test"
  vpc_id              = "vpc-12345678"
  public_subnet_id    = "subnet-public1"
  private_subnet_id   = "subnet-private1"
  internet_gateway_id = "igw-12345678"
  nat_gateway_id      = "nat-12345678"
}

run "route_tables_configure_igw_and_nat_routes" {
  command = plan

  module {
    source = "./modules/route_tables"
  }

  assert {
    condition     = one(aws_route_table.public.route).cidr_block == "0.0.0.0/0" && one(aws_route_table.public.route).gateway_id == "igw-12345678"
    error_message = "Public Route Table must route 0.0.0.0/0 to Internet Gateway."
  }

  assert {
    condition     = one(aws_route_table.private.route).cidr_block == "0.0.0.0/0" && one(aws_route_table.private.route).nat_gateway_id == "nat-12345678"
    error_message = "Private Route Table must route 0.0.0.0/0 to NAT Gateway."
  }

  assert {
    condition     = aws_route_table_association.public.subnet_id == "subnet-public1"
    error_message = "Public Route Table must be associated with Public Subnet."
  }

  assert {
    condition     = aws_route_table_association.private.subnet_id == "subnet-private1"
    error_message = "Private Route Table must be associated with Private Subnet."
  }
}

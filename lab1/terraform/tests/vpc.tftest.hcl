mock_provider "aws" {}

variables {
  project_name        = "nt548-test"
  vpc_cidr            = "10.0.0.0/16"
  public_subnet_cidr  = "10.0.1.0/24"
  private_subnet_cidr = "10.0.2.0/24"
  availability_zone   = "ap-southeast-1a"
}

run "vpc_module_creates_vpc_subnets_igw_and_default_sg" {
  command = plan

  module {
    source = "./modules/vpc"
  }

  assert {
    condition     = aws_vpc.this.cidr_block == "10.0.0.0/16"
    error_message = "VPC CIDR block must match input variable."
  }

  assert {
    condition     = aws_vpc.this.enable_dns_support == true && aws_vpc.this.enable_dns_hostnames == true
    error_message = "VPC must have DNS support and DNS hostnames enabled."
  }

  assert {
    condition     = aws_subnet.public.cidr_block == "10.0.1.0/24" && aws_subnet.public.map_public_ip_on_launch == true
    error_message = "Public subnet must use 10.0.1.0/24 and map public IP on launch."
  }

  assert {
    condition     = aws_subnet.private.cidr_block == "10.0.2.0/24" && aws_subnet.private.map_public_ip_on_launch == false
    error_message = "Private subnet must use 10.0.2.0/24 and not map public IP on launch."
  }

  assert {
    condition     = aws_internet_gateway.this.tags["Name"] == "nt548-test-igw"
    error_message = "Internet Gateway must be named properly."
  }

  assert {
    condition     = aws_default_security_group.this.tags["Name"] == "nt548-test-default-sg"
    error_message = "Default Security Group must be managed and tagged."
  }
}

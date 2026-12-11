mock_provider "aws" {}

variables {
  project_name     = "nt548-test"
  vpc_id           = "vpc-12345678"
  allowed_ssh_cidr = "203.0.113.10/32"
}

run "security_groups_restrict_ssh_and_private_ingress" {
  command = plan

  module {
    source = "./modules/security_groups"
  }

  assert {
    condition     = aws_vpc_security_group_ingress_rule.public_ssh.cidr_ipv4 == "203.0.113.10/32" && aws_vpc_security_group_ingress_rule.public_ssh.from_port == 22 && aws_vpc_security_group_ingress_rule.public_ssh.to_port == 22
    error_message = "Public EC2 SG must only allow SSH (port 22) from the specified CIDR."
  }

  assert {
    condition     = aws_vpc_security_group_ingress_rule.private_ssh.from_port == 22 && aws_vpc_security_group_ingress_rule.private_ssh.to_port == 22 && aws_vpc_security_group_ingress_rule.private_ssh.cidr_ipv4 == null
    error_message = "Private EC2 SG must allow SSH (port 22) only from Public EC2 SG."
  }
}

run "root_rejects_open_ssh_cidr" {
  command = plan

  variables {
    allowed_ssh_cidr = "0.0.0.0/0"
    ami_id           = "ami-0123456789abcdef0"
  }

  expect_failures = [
    var.allowed_ssh_cidr
  ]
}

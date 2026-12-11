resource "aws_security_group" "public_ec2" {
  name        = "${var.project_name}-public-ec2-sg"
  description = "Allow SSH from a specific trusted CIDR to Public EC2"
  vpc_id      = var.vpc_id

  tags = {
    Name = "${var.project_name}-public-ec2-sg"
    Tier = "public"
  }
}

resource "aws_vpc_security_group_ingress_rule" "public_ssh" {
  security_group_id = aws_security_group.public_ec2.id
  description       = "Allow SSH from specific IP/CIDR"
  cidr_ipv4         = var.allowed_ssh_cidr
  from_port         = 22
  to_port           = 22
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "public_all_outbound" {
  security_group_id = aws_security_group.public_ec2.id
  description       = "Allow all outbound traffic from Public EC2"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

resource "aws_security_group" "private_ec2" {
  name        = "${var.project_name}-private-ec2-sg"
  description = "Allow SSH only from Public EC2 Security Group"
  vpc_id      = var.vpc_id

  tags = {
    Name = "${var.project_name}-private-ec2-sg"
    Tier = "private"
  }
}

resource "aws_vpc_security_group_ingress_rule" "private_ssh" {
  #checkov:skip=CKV_AWS_24:Ingress is restricted to Public EC2 Security Group via referenced_security_group_id
  security_group_id            = aws_security_group.private_ec2.id
  description                  = "Allow SSH from Public EC2 SG"
  referenced_security_group_id = aws_security_group.public_ec2.id
  from_port                    = 22
  to_port                      = 22
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "private_all_outbound" {
  security_group_id = aws_security_group.private_ec2.id
  description       = "Allow outbound traffic via NAT Gateway"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

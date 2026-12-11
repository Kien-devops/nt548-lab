resource "aws_eip" "nat" {
  domain = "vpc"

  tags = {
    Name = "${var.project_name}-nat-eip"
  }
}

resource "aws_nat_gateway" "this" {
  allocation_id = aws_eip.nat.id
  subnet_id     = var.public_subnet_id

  tags = {
    Name = "${var.project_name}-nat-gw"
  }

  # Ensure Internet Gateway exists before NAT Gateway is provisioned
  lifecycle {
    precondition {
      condition     = length(var.internet_gateway_id) > 0
      error_message = "An Internet Gateway ID must be provided before creating a NAT Gateway."
    }
  }
}

variable "project_name" {
  description = "Project name prefix"
  type        = string
}

variable "vpc_id" {
  description = "VPC ID where Route Tables are created"
  type        = string
}

variable "public_subnet_id" {
  description = "Public Subnet ID"
  type        = string
}

variable "private_subnet_id" {
  description = "Private Subnet ID"
  type        = string
}

variable "internet_gateway_id" {
  description = "Internet Gateway ID for Public Route Table"
  type        = string
}

variable "nat_gateway_id" {
  description = "NAT Gateway ID for Private Route Table"
  type        = string
}

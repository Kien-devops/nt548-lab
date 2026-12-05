variable "project_name" {
  description = "Project name prefix"
  type        = string
}

variable "public_subnet_id" {
  description = "Public Subnet ID where the NAT Gateway is placed"
  type        = string
}

variable "internet_gateway_id" {
  description = "Internet Gateway ID to ensure VPC internet connectivity exists"
  type        = string
}

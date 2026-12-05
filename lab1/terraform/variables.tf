variable "aws_region" {
  description = "AWS region to deploy infrastructure"
  type        = string
  default     = "ap-southeast-1"
}

variable "project_name" {
  description = "Project name used for resource naming and tagging"
  type        = string
  default     = "nt548-lab1"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the Public Subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "private_subnet_cidr" {
  description = "CIDR block for the Private Subnet"
  type        = string
  default     = "10.0.2.0/24"
}

variable "availability_zone" {
  description = "Availability Zone for subnets"
  type        = string
  default     = "ap-southeast-1a"
}

variable "allowed_ssh_cidr" {
  description = "Specific IP/CIDR allowed to SSH into the Public EC2 instance (e.g., 203.0.113.10/32)"
  type        = string

  validation {
    condition     = can(cidrhost(var.allowed_ssh_cidr, 0)) && var.allowed_ssh_cidr != "0.0.0.0/0"
    error_message = "allowed_ssh_cidr must be a valid CIDR block and must not be 0.0.0.0/0 for security."
  }
}

variable "instance_type" {
  description = "EC2 instance type for Public and Private instances"
  type        = string
  default     = "t3.micro"
}

variable "ami_id" {
  description = "Optional AMI ID override. If null, latest Amazon Linux 2023 AMI is used."
  type        = string
  default     = null
}

variable "key_name" {
  description = "Existing EC2 Key Pair name for SSH access (optional)"
  type        = string
  default     = null
}

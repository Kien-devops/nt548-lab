variable "project_name" {
  description = "Project name prefix"
  type        = string
}

variable "vpc_id" {
  description = "VPC ID where Security Groups are created"
  type        = string
}

variable "allowed_ssh_cidr" {
  description = "Specific CIDR allowed to SSH (port 22) into Public EC2"
  type        = string
}

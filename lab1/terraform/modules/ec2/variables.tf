variable "project_name" {
  description = "Project name prefix"
  type        = string
}

variable "public_subnet_id" {
  description = "Public Subnet ID for Public EC2"
  type        = string
}

variable "private_subnet_id" {
  description = "Private Subnet ID for Private EC2"
  type        = string
}

variable "public_sg_id" {
  description = "Security Group ID for Public EC2"
  type        = string
}

variable "private_sg_id" {
  description = "Security Group ID for Private EC2"
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "ami_id" {
  description = "Optional AMI ID override"
  type        = string
  default     = null
}

variable "key_name" {
  description = "Optional EC2 Key Pair name"
  type        = string
  default     = null
}

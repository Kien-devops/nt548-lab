output "vpc_id" {
  description = "ID of the created VPC"
  value       = module.vpc.vpc_id
}

output "public_subnet_id" {
  description = "ID of the Public Subnet"
  value       = module.vpc.public_subnet_id
}

output "private_subnet_id" {
  description = "ID of the Private Subnet"
  value       = module.vpc.private_subnet_id
}

output "internet_gateway_id" {
  description = "ID of the Internet Gateway"
  value       = module.vpc.internet_gateway_id
}

output "default_security_group_id" {
  description = "ID of the VPC Default Security Group"
  value       = module.vpc.default_security_group_id
}

output "nat_gateway_id" {
  description = "ID of the NAT Gateway"
  value       = module.nat_gateway.nat_gateway_id
}

output "nat_gateway_public_ip" {
  description = "Elastic IP address associated with the NAT Gateway"
  value       = module.nat_gateway.nat_public_ip
}

output "public_route_table_id" {
  description = "ID of the Public Route Table"
  value       = module.route_tables.public_route_table_id
}

output "private_route_table_id" {
  description = "ID of the Private Route Table"
  value       = module.route_tables.private_route_table_id
}

output "public_ec2_sg_id" {
  description = "ID of the Public EC2 Security Group"
  value       = module.security_groups.public_sg_id
}

output "private_ec2_sg_id" {
  description = "ID of the Private EC2 Security Group"
  value       = module.security_groups.private_sg_id
}

output "public_ec2_id" {
  description = "ID of the Public EC2 instance"
  value       = module.ec2.public_instance_id
}

output "public_ec2_public_ip" {
  description = "Public IP address of the Public EC2 instance"
  value       = module.ec2.public_instance_public_ip
}

output "private_ec2_id" {
  description = "ID of the Private EC2 instance"
  value       = module.ec2.private_instance_id
}

output "private_ec2_private_ip" {
  description = "Private IP address of the Private EC2 instance"
  value       = module.ec2.private_instance_private_ip
}

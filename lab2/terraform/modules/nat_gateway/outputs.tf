output "nat_gateway_id" {
  description = "ID of the NAT Gateway"
  value       = aws_nat_gateway.this.id
}

output "nat_eip_id" {
  description = "Allocation ID of the Elastic IP"
  value       = aws_eip.nat.id
}

output "nat_public_ip" {
  description = "Public IP address of the NAT Gateway"
  value       = aws_eip.nat.public_ip
}

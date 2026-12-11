output "public_route_table_id" {
  description = "ID of the Public Route Table"
  value       = aws_route_table.public.id
}

output "private_route_table_id" {
  description = "ID of the Private Route Table"
  value       = aws_route_table.private.id
}

output "public_association_id" {
  description = "ID of the Public Subnet route table association"
  value       = aws_route_table_association.public.id
}

output "private_association_id" {
  description = "ID of the Private Subnet route table association"
  value       = aws_route_table_association.private.id
}

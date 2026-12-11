mock_provider "aws" {}

variables {
  project_name      = "nt548-test"
  public_subnet_id  = "subnet-public1"
  private_subnet_id = "subnet-private1"
  public_sg_id      = "sg-public1"
  private_sg_id     = "sg-private1"
  instance_type     = "t3.micro"
  ami_id            = "ami-0123456789abcdef0"
}

run "ec2_module_creates_public_and_private_instances" {
  command = plan

  module {
    source = "./modules/ec2"
  }

  assert {
    condition     = aws_instance.public.subnet_id == "subnet-public1" && aws_instance.public.associate_public_ip_address == true
    error_message = "Public EC2 must be in Public Subnet with a public IP."
  }

  assert {
    condition     = aws_instance.public.metadata_options[0].http_tokens == "required" && aws_instance.public.root_block_device[0].encrypted == true
    error_message = "Public EC2 must enforce IMDSv2 and encrypted root EBS volume."
  }

  assert {
    condition     = aws_instance.private.subnet_id == "subnet-private1" && aws_instance.private.associate_public_ip_address == false
    error_message = "Private EC2 must be in Private Subnet without a public IP."
  }

  assert {
    condition     = aws_instance.private.metadata_options[0].http_tokens == "required" && aws_instance.private.root_block_device[0].encrypted == true
    error_message = "Private EC2 must enforce IMDSv2 and encrypted root EBS volume."
  }
}

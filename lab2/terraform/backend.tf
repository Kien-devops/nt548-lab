terraform {
  backend "s3" {
    bucket  = "nt548-lab2-tfstate-620306387033"
    key     = "lab2/terraform.tfstate"
    region  = "ap-southeast-1"
    encrypt = true
  }
}

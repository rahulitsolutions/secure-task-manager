terraform {
  backend "s3" {
    bucket       = "secure-task-manager-terraform-states-305241528251"
    key          = "dev/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

# Démonstration sur LocalStack uniquement : l'état est écrit dans un bucket S3 émulé.
terraform {
  required_version = ">= 1.10"
  backend "s3" {
    bucket                      = "capstone-tfstate"
    key                         = "tp07/demo.tfstate"
    region                      = "us-east-1"
    access_key                  = "test"
    secret_key                  = "test"
    endpoints                   = { s3 = "http://127.0.0.1:4566" }
    use_path_style              = true
    use_lockfile                = true
    skip_credentials_validation = true
    skip_metadata_api_check     = true
    skip_requesting_account_id  = true
  }
}

resource "terraform_data" "demo" {
  input = "capstone-tp07"
}

output "namespace" {
  value = terraform_data.demo.output
}

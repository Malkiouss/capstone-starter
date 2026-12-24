# Lit, sans pouvoir la modifier, une sortie de l'état distant écrit par producteur.tf.
data "terraform_remote_state" "tp07" {
  backend = "s3"
  config = {
    bucket                      = "capstone-tfstate"
    key                         = "tp07/demo.tfstate"
    region                      = "us-east-1"
    access_key                  = "test"
    secret_key                  = "test"
    endpoints                   = { s3 = "http://127.0.0.1:4566" }
    use_path_style              = true
    skip_credentials_validation = true
    skip_metadata_api_check     = true
    skip_requesting_account_id  = true
  }
}

output "namespace_lu" {
  value = data.terraform_remote_state.tp07.outputs.namespace
}

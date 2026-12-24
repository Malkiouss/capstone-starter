# Tags obligatoires : le plan échoue si l'un des trois manque ou est vide.
variable "tags" {
  type = map(string)
  default = {
    Project     = "capstone"
    Environment = "local"
    Owner       = "tp08"
  }
  validation {
    condition     = alltrue([for t in ["Project", "Environment", "Owner"] : try(length(var.tags[t]) > 0, false)])
    error_message = "Tags obligatoires : Project, Environment et Owner."
  }
}

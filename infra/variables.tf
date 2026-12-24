variable "namespace" {
  type    = string
  default = "capstone-tp07"
  validation {
    condition     = can(regex("^capstone-tp07(-[a-z0-9]+)?$", var.namespace))
    error_message = "Utiliser le namespace réservé au TP07."
  }
}

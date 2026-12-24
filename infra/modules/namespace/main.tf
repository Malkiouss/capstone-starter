variable "name" { type = string }
resource "kubernetes_namespace" "lab" {
  metadata { name = var.name }
}
resource "kubernetes_config_map" "settings" {
  metadata {
    name      = "tp07-settings"
    namespace = kubernetes_namespace.lab.metadata[0].name
  }
  data = { LOG_LEVEL = "info" }
}
output "name" { value = kubernetes_namespace.lab.metadata[0].name }

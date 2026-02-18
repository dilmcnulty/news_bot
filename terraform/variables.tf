variable "project_id" {
  description = "GCP Project ID"
  type = string
}

variable "finnhub_key" {
  description = "API key for Finnhub"
  type = string
  sensitive = true
}

variable "n8n_service_account" {
  description = "The service account email for n8n"
  type        = string
}
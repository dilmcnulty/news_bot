# terraform/main.tf
data "google_client_openid_userinfo" "me" {}

provider "google" {
  project = var.project_id
  region  = "us-central1"
}

resource "google_artifact_registry_repository" "repo" {
  location      = "us-central1"
  repository_id = "news-bot-repo"
  description   = "Docker repository for News Bot"
  format        = "DOCKER"
}

resource "google_cloud_run_service" "news_bot" {
  name     = "news-bot-service"
  location = "us-central1"

  template {
    spec {
      containers {
        image = "us-central1-docker.pkg.dev/${var.project_id}/news-bot-repo/news-bot:latest"

        resources {
          limits = {
            memory = "2Gi"
            cpu    = "1000m"
          }
        }

        env {
          name  = "GCP_PROJECT_ID"
          value = var.project_id
        }
        env {
          name  = "FINNHUB_API_KEY"
          value = var.finnhub_key
        }
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }
}

data "google_client_config" "current" {}

resource "google_cloud_run_service_iam_binding" "invokers" {
  location = google_cloud_run_service.news_bot.location
  project  = google_cloud_run_service.news_bot.project
  service  = google_cloud_run_service.news_bot.name
  role     = "roles/run.invoker"

  members = [
    # N8N Service Account
    "serviceAccount:${var.n8n_service_account}",
    "user:${data.google_client_openid_userinfo.me.email}"
  ]
}

resource "google_project_iam_member" "firestore_user" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = "serviceAccount:${google_cloud_run_service.news_bot.template[0].spec[0].service_account_name}"
}
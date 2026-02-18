# News Bot

This project is a Python application designed to fetch financial news for stock tickers, analyze the sentiment of headlines using a deep learning model, and manage the news state for efficient retrieval and processing. It exposes its functionality via a FastAPI web API, making it suitable for integration with workflow automation tools like n8n.

## Table of Contents
- [Features](#features)
- [Architecture & Components](#architecture--components)
- [Setup & Installation](#setup--installation)
- [Usage](#usage)
- [Development](#development)
- [Infrastructure](#infrastructure)
- [Testing](#testing)

## Features
- **Financial News Aggregation**: Fetches real-time or historical financial news for specific stock tickers from external APIs (e.g., Finnhub).
- **Sentiment Analysis**: Utilizes a specialized FinBERT deep learning model (from Hugging Face Transformers) to perform sentiment analysis on news headlines, categorizing them as positive, negative, or neutral and providing a sentiment score.
- **State Management**: Efficiently stores and caches news articles and their sentiment states in Google Cloud Firestore.
- **Data Compression**: News articles are compressed using `gzip` before being stored in Firestore to optimize storage costs and retrieval performance.
- **RESTful API**: Provides a FastAPI web interface for triggering news synchronization and retrieving sentiment analysis results.
- **Containerized Deployment**: Ready for deployment using Docker.
- **Infrastructure as Code**: Terraform configurations are provided for managing cloud infrastructure (e.g., Firestore).

## Architecture & Components

The application is structured into several key modules:

-   `src/main.py`: The entry point for the FastAPI web application. It initializes all core components (repository, clients, orchestrator, AI analyzer) and defines the API endpoints, including a health check and the primary `/sync/{ticker}` endpoint for news fetching and sentiment analysis.
-   `src/ai.py`: Contains the `SentimentAnaylzer` class, which loads and uses the `ProsusAI/finbert` model for performing sentiment analysis on news headlines. It employs a singleton pattern to ensure the large AI model is loaded only once.
-   `src/orchestrator.py`: The `NewsOrchestrator` coordinates the news fetching and state management logic. It intelligently decides whether to retrieve news from the cache, fetch new news from external APIs, merge new data, and persist the updated state.
-   `src/manager.py`: The `StateManager` acts as an abstraction layer for news state. It manages an in-memory cache and interacts with the `FirestoreRepository` to retrieve and save `TickerNewsState` objects.
-   `src/repository.py`: The `FirestoreRepository` is responsible for direct interaction with Google Cloud Firestore. It handles the serialization, compression (`gzip`), and deserialization of `TickerNewsState` objects for efficient storage and retrieval.
-   `src/clients.py`: Defines abstract `BaseNewsClient` and concrete implementations (e.g., `FinnhubClient`) for interacting with external news APIs. These clients are responsible for fetching raw news data and converting it into the application's `NewsArticle` model.
-   `src/models.py`: Contains Pydantic models (`NewsArticle`, `TickerNewsState`, `ShortTermSentiment`, `N8NResponse`) that define the data structures used throughout the application, ensuring data validation and clarity.
-   `src/utils.py`: Provides utility functions, notably `compress_articles` and `decompress_articles`, which handle the `gzip` compression and decompression of news article data for storage optimization.
-   `requirements.txt`: Lists all Python package dependencies required for the project.
-   `Dockerfile`: Specifies how to build a Docker image for the application, including installing dependencies and running the FastAPI server.
-   `terraform/`: Contains Terraform configurations for deploying and managing the necessary cloud infrastructure (e.g., Google Cloud Firestore, potentially Cloud Run or GKE for the application).

## Setup & Installation

### Prerequisites
- Python 3.9+
- Docker (optional, for containerized deployment)
- Google Cloud SDK (for Firestore access and Terraform)
- Terraform (for infrastructure deployment)

### Local Development
1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-repo/news_bot.git
    cd news_bot
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```
3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Set up Environment Variables:**
    Create a `.env` file in the project root based on `.env.example` (or similar) and fill in your API keys and Google Cloud Project ID.
    ```
    GCP_PROJECT_ID="your-google-cloud-project-id"
    FINNHUB_API_KEY="your-finnhub-api-key"
    STOCKDATA_API_KEY="your-stockdata-api-key" # Only if using StockDataClient
    ```
    *You will need to obtain API keys from Finnhub (and/or StockData.org) and set up a Google Cloud Project with Firestore enabled.*

5.  **Run the application locally:**
    ```bash
    uvicorn src.main:app --reload
    ```
    The API will be available at `http://127.0.0.1:8000`.

### Docker
To build and run the Docker image:
```bash
docker build -t news-bot .
docker run -p 8000:8080 news-bot
```

## Usage

### API Endpoints

-   **Health Check**:
    `GET /`
    Returns `{"status": "ok", "project": "your-project-id"}`

-   **Synchronize News and Get Sentiment**:
    `GET /sync/{ticker}?force_api={boolean}`
    -   `ticker` (path parameter): The stock ticker symbol (e.g., `AAPL`, `MSFT`).
    -   `force_api` (query parameter, optional): If `true`, forces a fresh fetch from the news API regardless of cached data. Defaults to `false`.
    -   Returns a list containing the short-term sentiment for the given ticker:
        ```json
        [
            {
                "shortTermSentiment": {
                    "category": "positive",
                    "score": 0.85
                }
            }
        ]
        ```

## Development

### Adding New News Clients
1.  Create a new class in `src/clients.py` that inherits from `BaseNewsClient`.
2.  Implement the `fetch_news` method to interact with the new API and parse its response into `NewsArticle` objects.
3.  Update `src/main.py` to instantiate and use the new client if desired, or modify `orchestrator.py` to support multiple clients.

### Modifying Sentiment Model
The `src/ai.py` module can be updated to use different Hugging Face models or custom sentiment analysis logic. Ensure the model supports the expected input/output format.

## Infrastructure

The `terraform/` directory contains configurations for deploying necessary cloud resources.
-   `main.tf`: Defines the main resources (e.g., Google Cloud Firestore database).
-   `variables.tf`: Contains variable definitions for Terraform configuration.

To deploy infrastructure:
1.  Navigate to the `terraform/` directory.
2.  Initialize Terraform: `terraform init`
3.  Review the plan: `terraform plan`
4.  Apply the configuration: `terraform apply`

## Testing

The project includes unit and integration tests.
To run tests:
```bash
pytest
```
The `tests/` directory contains:
-   `test_clients.py`: Tests for news client integrations.
-   `test_manager.py`: Tests for the state management logic.
-   `test_orchestrator.py`: Tests for the news orchestration flow.
-   `test_integration.py`: Higher-level integration tests.
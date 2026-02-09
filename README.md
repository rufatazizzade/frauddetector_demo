# Document Fraud Detection System

A robust, multi-layered document fraud detection system built with Python, FastAPI, and OpenCV.

## Features

- **Layer 1 (Pre-Security)**: MIME validation, metadata inspection, and hashing.
- **Layer 2 (Document Intelligence)**: CV analysis (blur/noise) and OCR/Semantic validation.
- **Layer 3 (Behavior Analysis)**: Session anomaly detection.
- **Layer 4 (Decision Engine)**: Weighted risk scoring and automated decision making.
- **Layer 5 (Explainability)**: Detailed risk breakdown and feedback loop.

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (Optional)

## Quick Start

### Option 1: Docker (Recommended)

1.  Clone the repository.
2.  Run the stack:
    ```bash
    docker compose up --build
    ```
    The API will be available at `http://localhost:8000`.

### Option 2: Local Development

If runnning without Docker:

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Start the API**:
    ```bash
    python -m uvicorn api.main:app --host 0.0.0.0 --port 8001
    ```
    *Note: Using port 8001 to avoid conflicts. Celery/Redis are disabled in local mode.*

3.  **Run Tests**:
    ```bash
    python test_e2e.py
    ```

## API Usage

### Upload a Document
```bash
curl -X POST "http://localhost:8001/api/v1/documents/upload" \
  -F "file=@/path/to/passport.jpg"
```

### Check Status
```bash
curl "http://localhost:8001/api/v1/documents/{document_id}"
```

### Submit Feedback
```bash
curl -X POST "http://localhost:8001/api/v1/admin/{document_id}/feedback" \
  -H "Content-Type: application/json" \
  -d '{"actual_decision": "approve", "comments": "LGTM", "reviewer_id": "admin"}'
```

## Project Structure

- `api/`: FastAPI application and endpoints.
- `core/`: Configuration and logging.
- `services/`: Business logic for all 5 security layers.
- `workers/`: Background task processing.

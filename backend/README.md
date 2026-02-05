# PhishGuard AI - Backend

FastAPI backend for phishing detection system.

## Setup

```bash
pip install -r requirements.txt
python -m nltk.downloader stopwords punkt
```

## Train Model

```bash
python ml/train_model.py
```

## Run Server

```bash
uvicorn app:app --reload
```

Server runs on `http://localhost:8000`

## API Documentation

Interactive API docs: `http://localhost:8000/docs`

## Endpoints

- `POST /api/analyze-text` - Analyze text messages
- `POST /api/analyze-url` - Analyze URLs
- `GET /health` - Health check

## Project Structure

```
backend/
├── app.py                  # FastAPI application
├── routes/                 # API endpoints
├── ml/                     # ML models and training
├── utils/                  # Helper functions
└── requirements.txt
```

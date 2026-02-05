# Architecture

## System Architecture

PhishGuard AI follows a modern three-tier architecture with clear separation of concerns.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Interface                        │
│                     (React Dashboard)                        │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │  /analyze-text   │         │  /analyze-url    │         │
│  └────────┬─────────┘         └────────┬─────────┘         │
└───────────┼──────────────────────────────┼──────────────────┘
            │                              │
            ↓                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Processing Layer                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Text Preprocessing (NLP)                 │  │
│  │  • Tokenization  • Stopword Removal  • Normalization │  │
│  └────────────────────────┬─────────────────────────────┘  │
│                           ↓                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Feature Extraction Engine                  │  │
│  │  • Urgency Detection  • Threat Analysis              │  │
│  │  • Emotional Triggers • Financial Keywords           │  │
│  │  • URL Patterns      • Formatting Analysis           │  │
│  └────────────────────────┬─────────────────────────────┘  │
│                           ↓                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Parallel Analysis Pipeline                    │  │
│  │  ┌──────────────────┐    ┌──────────────────┐       │  │
│  │  │  ML Classifier   │    │  Rule-Based      │       │  │
│  │  │  (Random Forest) │    │  Analyzer        │       │  │
│  │  └────────┬─────────┘    └────────┬─────────┘       │  │
│  │           └──────────┬─────────────┘                 │  │
│  └──────────────────────┼───────────────────────────────┘  │
│                         ↓                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Risk Score Calculation & Aggregation          │  │
│  └────────────────────────┬─────────────────────────────┘  │
│                           ↓                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Explainable AI Layer                          │  │
│  │  • Generate Human-Readable Explanations              │  │
│  │  • Map Features to Reasons                           │  │
│  │  • Provide Actionable Insights                       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                      Data Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Trained ML   │  │ TF-IDF       │  │ Training     │     │
│  │ Model (.pkl) │  │ Vectorizer   │  │ Datasets     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer (React)

**Components:**
- `Dashboard.jsx`: Main application container
- `InputBox.jsx`: User input interface
- `RiskMeter.jsx`: Visual risk display
- `Explanation.jsx`: Results presentation

**Responsibilities:**
- User interaction
- Input validation
- API communication
- Results visualization

### 2. API Layer (FastAPI)

**Endpoints:**
- `POST /api/analyze-text`: Text message analysis
- `POST /api/analyze-url`: URL analysis
- `GET /health`: Health check

**Responsibilities:**
- Request validation
- Route handling
- Response formatting
- Error handling
- CORS management

### 3. Processing Layer

#### Text Preprocessing Module
```python
Input Text → Lowercase → Remove Special Chars → Tokenize → Remove Stopwords → Output
```

#### Feature Extraction Module
Extracts 14+ features:
- Urgency word count
- Threat word count
- Reward word count
- Financial keyword count
- Emotional word count
- URL presence
- Shortened URL detection
- Excessive punctuation
- ALL CAPS usage
- Currency symbols
- Number presence
- Text length
- Word count
- Pattern matches

#### ML Model Module
- **Input**: TF-IDF vectorized text
- **Model**: Random Forest (100 trees, max_depth=10)
- **Output**: Probability score (0-1)

#### Rule-Based Analyzer
- Pattern matching
- Keyword detection
- Heuristic scoring
- Domain analysis

### 4. Data Layer

**Model Files:**
- `phishing_model.pkl`: Trained Random Forest model
- `vectorizer.pkl`: TF-IDF vectorizer

**Datasets:**
- `phishing_emails.csv`: Phishing samples
- `benign_messages.csv`: Legitimate messages

## Data Flow

### Text Analysis Flow
```
1. User submits text
2. Frontend sends POST to /api/analyze-text
3. Backend preprocesses text (NLP)
4. Extract features from text
5. Vectorize with TF-IDF
6. ML model predicts probability
7. Rule-based analyzer calculates score
8. Combine scores (weighted average)
9. Generate explanations
10. Return JSON response
11. Frontend displays results
```

### URL Analysis Flow
```
1. User submits URL
2. Frontend sends POST to /api/analyze-url
3. Parse URL components
4. Check domain patterns
5. Analyze URL structure
6. Apply heuristic rules
7. Calculate risk score
8. Generate explanations
9. Return JSON response
10. Frontend displays results
```

## API Response Format

```json
{
  "risk_score": 87,
  "verdict": "Dangerous",
  "scam_category": "Account Suspension Scam",
  "explanations": [
    "🚨 Urgent language detected (2 instances)",
    "⚠️ Threat language found (1 instances)",
    "🔗 Shortened URL detected - hides real destination"
  ]
}
```

## Scalability Considerations

### Current Design
- Synchronous processing
- In-memory model loading
- Single-instance deployment

### Future Scaling Options
1. **Horizontal Scaling**: Load balancer + multiple API instances
2. **Caching**: Redis for frequent queries
3. **Async Processing**: Celery for batch analysis
4. **Database**: PostgreSQL for logging and analytics
5. **CDN**: Static frontend hosting
6. **Containerization**: Docker + Kubernetes

## Security Architecture

### API Security
- CORS restrictions
- Input validation
- Rate limiting (future)
- API key authentication (future)

### Data Security
- No PII storage
- Ephemeral processing
- HTTPS enforcement (production)

## Performance Metrics

- **Response Time**: <100ms average
- **Throughput**: 100+ requests/second (single instance)
- **Model Size**: ~5MB
- **Memory Usage**: ~200MB
- **CPU Usage**: Low (optimized sklearn)

## Deployment Architecture

### Development
```
localhost:3000 (React) → localhost:8000 (FastAPI)
```

### Production
```
CloudFront (CDN) → S3 (Static Frontend)
                ↓
            ALB (Load Balancer)
                ↓
            ECS/EC2 (API Containers)
                ↓
            S3 (Model Storage)
```

## Technology Choices Rationale

| Component | Technology | Reason |
|-----------|-----------|---------|
| API Framework | FastAPI | Fast, modern, auto-docs, async support |
| ML Library | scikit-learn | Lightweight, proven, easy deployment |
| NLP | NLTK | Comprehensive, well-documented |
| Frontend | React | Component-based, popular, fast |
| Vectorization | TF-IDF | Effective for text classification |
| Model | Random Forest | Robust, interpretable, no overfitting |

## Monitoring & Observability (Future)

- Request logging
- Error tracking (Sentry)
- Performance metrics (Prometheus)
- User analytics
- Model performance tracking

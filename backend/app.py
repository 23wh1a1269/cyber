from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.analyze_text import router as text_router
from routes.analyze_url import router as url_router

app = FastAPI(
    title="PhishGuard AI API",
    description="Real-Time Phishing & Social Engineering Detection System",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(text_router, prefix="/api", tags=["Text Analysis"])
app.include_router(url_router, prefix="/api", tags=["URL Analysis"])

@app.get("/")
async def root():
    return {
        "message": "PhishGuard AI API",
        "status": "active",
        "endpoints": ["/api/analyze-text", "/api/analyze-url"]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

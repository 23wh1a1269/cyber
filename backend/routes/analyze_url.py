from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from utils.url_analysis import analyze_url_features

router = APIRouter()

class URLRequest(BaseModel):
    url: str

class URLAnalysisResponse(BaseModel):
    risk_score: int
    verdict: str
    scam_category: str
    explanations: list[str]

@router.post("/analyze-url", response_model=URLAnalysisResponse)
async def analyze_url(request: URLRequest):
    """
    Analyze URL for suspicious patterns and phishing indicators.
    """
    try:
        if not request.url or len(request.url.strip()) < 5:
            raise HTTPException(status_code=400, detail="Invalid URL")
        
        # Analyze URL
        result = analyze_url_features(request.url)
        
        return URLAnalysisResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"URL analysis failed: {str(e)}")

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ml.model import PhishingDetector
from utils.text_preprocessing import preprocess_text

router = APIRouter()
detector = PhishingDetector()

class TextRequest(BaseModel):
    text: str

class AnalysisResponse(BaseModel):
    risk_score: int
    verdict: str
    scam_category: str
    explanations: list[str]

@router.post("/analyze-text", response_model=AnalysisResponse)
async def analyze_text(request: TextRequest):
    """
    Analyze text message for phishing indicators.
    Returns risk score, verdict, category, and explanations.
    """
    try:
        if not request.text or len(request.text.strip()) < 5:
            raise HTTPException(status_code=400, detail="Text too short to analyze")
        
        # Preprocess text
        processed_text = preprocess_text(request.text)
        
        # Get prediction and explanations
        result = detector.analyze(request.text, processed_text)
        
        return AnalysisResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

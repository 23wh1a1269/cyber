import os
import joblib
import numpy as np
from ml.feature_extraction import extract_features, generate_explanations

class PhishingDetector:
    """
    Main phishing detection model class.
    Loads trained model and performs predictions with explanations.
    """
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.load_model()
    
    def load_model(self):
        """Load trained model and vectorizer."""
        model_path = os.path.join(os.path.dirname(__file__), 'phishing_model.pkl')
        vectorizer_path = os.path.join(os.path.dirname(__file__), 'vectorizer.pkl')
        
        try:
            if os.path.exists(model_path) and os.path.exists(vectorizer_path):
                self.model = joblib.load(model_path)
                self.vectorizer = joblib.load(vectorizer_path)
                print("✓ Model loaded successfully")
            else:
                print("⚠ Model not found. Using rule-based detection.")
                self.model = None
        except Exception as e:
            print(f"⚠ Error loading model: {e}. Using rule-based detection.")
            self.model = None
    
    def analyze(self, original_text, processed_text):
        """
        Analyze text and return risk assessment.
        """
        # Extract features
        features = extract_features(original_text, processed_text)
        
        # Calculate rule-based risk score
        risk_score = self._calculate_risk_score(features)
        
        # If model is available, combine with ML prediction
        if self.model and self.vectorizer:
            try:
                # Vectorize text
                text_vector = self.vectorizer.transform([processed_text])
                
                # Get prediction probability
                ml_proba = self.model.predict_proba(text_vector)[0][1]  # Probability of phishing
                ml_score = int(ml_proba * 100)
                
                # Combine rule-based and ML scores (weighted average)
                risk_score = int(0.6 * ml_score + 0.4 * risk_score)
            except Exception as e:
                print(f"ML prediction failed: {e}")
        
        # Cap at 100
        risk_score = min(risk_score, 100)
        
        # Determine verdict
        if risk_score >= 70:
            verdict = "Dangerous"
            scam_category = "High-Risk Phishing Attempt"
        elif risk_score >= 40:
            verdict = "Suspicious"
            scam_category = "Potential Social Engineering"
        else:
            verdict = "Safe"
            scam_category = "Low Risk Message"
        
        # Generate explanations
        explanations = generate_explanations(features, original_text)
        
        if not explanations:
            explanations.append("✅ No significant phishing indicators detected")
        
        return {
            "risk_score": risk_score,
            "verdict": verdict,
            "scam_category": scam_category,
            "explanations": explanations
        }
    
    def _calculate_risk_score(self, features):
        """
        Calculate risk score based on extracted features.
        """
        score = 0
        
        # Urgency indicators
        score += features['urgency_count'] * 10
        
        # Threat indicators
        score += features['threat_count'] * 12
        
        # Reward indicators
        score += features['reward_count'] * 8
        
        # Financial indicators
        score += features['financial_count'] * 7
        
        # Emotional manipulation
        score += features['emotional_count'] * 6
        
        # URL indicators
        if features['has_url']:
            score += 10
        if features['has_short_url']:
            score += 15
        
        # Formatting indicators
        if features['excessive_punctuation']:
            score += 8
        if features['has_caps']:
            score += 7
        
        return min(score, 100)

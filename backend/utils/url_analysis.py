import re
from urllib.parse import urlparse

# Suspicious URL patterns
SUSPICIOUS_KEYWORDS = [
    'login', 'verify', 'account', 'secure', 'update', 'confirm',
    'banking', 'paypal', 'amazon', 'netflix', 'suspended', 'locked'
]

URL_SHORTENERS = [
    'bit.ly', 'tinyurl.com', 'goo.gl', 't.co', 'ow.ly', 'is.gd',
    'buff.ly', 'adf.ly', 'short.link', 'tiny.cc'
]

SUSPICIOUS_TLDS = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top']

def analyze_url_features(url):
    """
    Analyze URL for phishing indicators.
    Returns risk score, verdict, category, and explanations.
    """
    risk_score = 0
    explanations = []
    
    try:
        parsed = urlparse(url.lower())
        domain = parsed.netloc
        path = parsed.path
        
        # Check for IP address instead of domain
        if re.match(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', domain):
            risk_score += 30
            explanations.append("⚠️ Uses IP address instead of domain name")
        
        # Check for URL shorteners
        if any(shortener in domain for shortener in URL_SHORTENERS):
            risk_score += 25
            explanations.append("⚠️ Shortened URL detected - hides real destination")
        
        # Check for suspicious TLDs
        if any(domain.endswith(tld) for tld in SUSPICIOUS_TLDS):
            risk_score += 20
            explanations.append("⚠️ Suspicious top-level domain (TLD)")
        
        # Check for suspicious keywords
        suspicious_found = [kw for kw in SUSPICIOUS_KEYWORDS if kw in url.lower()]
        if suspicious_found:
            risk_score += len(suspicious_found) * 5
            explanations.append(f"⚠️ Suspicious keywords found: {', '.join(suspicious_found[:3])}")
        
        # Check for excessive subdomains
        subdomain_count = domain.count('.')
        if subdomain_count > 3:
            risk_score += 15
            explanations.append("⚠️ Excessive subdomains detected")
        
        # Check for @ symbol (credential phishing)
        if '@' in url:
            risk_score += 35
            explanations.append("🚨 Contains @ symbol - possible credential theft attempt")
        
        # Check for long URL (obfuscation)
        if len(url) > 100:
            risk_score += 10
            explanations.append("⚠️ Unusually long URL - possible obfuscation")
        
        # Check for HTTPS
        if parsed.scheme != 'https':
            risk_score += 15
            explanations.append("⚠️ Not using secure HTTPS protocol")
        
        # Check for suspicious characters
        if any(char in url for char in ['%', '&', '=', '?']) and len(url) > 80:
            risk_score += 10
            explanations.append("⚠️ Complex URL structure with many parameters")
        
    except Exception as e:
        risk_score = 50
        explanations.append(f"⚠️ Malformed URL structure")
    
    # Cap risk score at 100
    risk_score = min(risk_score, 100)
    
    # Determine verdict
    if risk_score >= 70:
        verdict = "Dangerous"
        scam_category = "High-Risk Phishing URL"
    elif risk_score >= 40:
        verdict = "Suspicious"
        scam_category = "Potentially Malicious URL"
    else:
        verdict = "Safe"
        scam_category = "Low Risk"
    
    if not explanations:
        explanations.append("✅ No major suspicious indicators detected")
    
    return {
        "risk_score": risk_score,
        "verdict": verdict,
        "scam_category": scam_category,
        "explanations": explanations
    }

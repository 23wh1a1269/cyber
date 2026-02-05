import re

# Phishing indicator keywords
URGENCY_WORDS = [
    'urgent', 'immediately', 'now', 'asap', 'hurry', 'quick', 'fast',
    'limited time', 'expires', 'today only', 'act now', 'don\'t wait'
]

THREAT_WORDS = [
    'suspend', 'suspended', 'locked', 'blocked', 'terminated', 'closed',
    'unauthorized', 'unusual activity', 'security alert', 'compromised',
    'verify', 'confirm', 'update required', 'action required'
]

REWARD_WORDS = [
    'won', 'winner', 'prize', 'reward', 'congratulations', 'selected',
    'claim', 'free', 'gift', 'bonus', 'cash', 'million', 'thousand'
]

FINANCIAL_WORDS = [
    'bank', 'account', 'credit card', 'payment', 'refund', 'tax',
    'irs', 'paypal', 'transaction', 'invoice', 'billing'
]

EMOTIONAL_WORDS = [
    'help', 'emergency', 'problem', 'issue', 'error', 'failed',
    'warning', 'alert', 'attention', 'important', 'critical'
]

def extract_features(text, processed_text):
    """
    Extract phishing-related features from text.
    Returns a dictionary of features and their values.
    """
    features = {}
    text_lower = text.lower()
    
    # Count urgency words
    features['urgency_count'] = sum(1 for word in URGENCY_WORDS if word in text_lower)
    
    # Count threat words
    features['threat_count'] = sum(1 for word in THREAT_WORDS if word in text_lower)
    
    # Count reward words
    features['reward_count'] = sum(1 for word in REWARD_WORDS if word in text_lower)
    
    # Count financial words
    features['financial_count'] = sum(1 for word in FINANCIAL_WORDS if word in text_lower)
    
    # Count emotional words
    features['emotional_count'] = sum(1 for word in EMOTIONAL_WORDS if word in text_lower)
    
    # Check for URLs
    features['has_url'] = 1 if re.search(r'http[s]?://', text) else 0
    
    # Check for shortened URLs
    features['has_short_url'] = 1 if any(x in text_lower for x in ['bit.ly', 'tinyurl', 'goo.gl']) else 0
    
    # Check for excessive punctuation (!!!, ???)
    features['excessive_punctuation'] = 1 if re.search(r'[!?]{2,}', text) else 0
    
    # Check for ALL CAPS words
    features['has_caps'] = 1 if re.search(r'\b[A-Z]{4,}\b', text) else 0
    
    # Check for currency symbols
    features['has_currency'] = 1 if re.search(r'[$€£¥₹]', text) else 0
    
    # Check for numbers (amounts, phone numbers)
    features['has_numbers'] = 1 if re.search(r'\d+', text) else 0
    
    # Text length
    features['text_length'] = len(text)
    
    # Word count
    features['word_count'] = len(text.split())
    
    return features

def generate_explanations(features, text):
    """
    Generate human-readable explanations based on features.
    """
    explanations = []
    
    if features['urgency_count'] > 0:
        explanations.append(f"🚨 Urgent language detected ({features['urgency_count']} instances)")
    
    if features['threat_count'] > 0:
        explanations.append(f"⚠️ Threat language found ({features['threat_count']} instances)")
    
    if features['reward_count'] > 0:
        explanations.append(f"💰 Reward/prize language detected - common in scams")
    
    if features['financial_count'] > 0:
        explanations.append(f"💳 Financial keywords present - verify sender carefully")
    
    if features['emotional_count'] > 1:
        explanations.append(f"😰 High emotional manipulation detected")
    
    if features['has_short_url']:
        explanations.append("🔗 Shortened URL detected - hides real destination")
    
    if features['excessive_punctuation']:
        explanations.append("❗ Excessive punctuation - creates false urgency")
    
    if features['has_caps']:
        explanations.append("📢 ALL CAPS text - aggressive tone")
    
    # Check for common phishing patterns
    text_lower = text.lower()
    if 'click here' in text_lower or 'click now' in text_lower:
        explanations.append("🖱️ Suspicious call-to-action detected")
    
    if 'verify your account' in text_lower or 'confirm your identity' in text_lower:
        explanations.append("🎣 Classic phishing pattern: account verification request")
    
    return explanations

"""
Multi-modal analysis for images, attachments, and email headers.
"""

from PIL import Image
import pytesseract
import re

class MultiModalAnalyzer:
    """
    Analyze multiple aspects of phishing attempts:
    - OCR for image-based phishing
    - Email header analysis
    - Attachment scanning
    - HTML structure analysis
    """
    
    def __init__(self):
        self.suspicious_patterns = []
    
    def analyze_image(self, image_path):
        """
        Extract text from image using OCR and analyze for phishing.
        Detects phishing content hidden in images.
        """
        try:
            # Open image
            img = Image.open(image_path)
            
            # Extract text using OCR
            text = pytesseract.image_to_string(img)
            
            # Analyze extracted text
            risk_score = 0
            flags = []
            
            # Check for common phishing keywords in image
            phishing_keywords = [
                'verify account', 'suspended', 'urgent', 'click here',
                'confirm identity', 'update payment', 'security alert'
            ]
            
            text_lower = text.lower()
            for keyword in phishing_keywords:
                if keyword in text_lower:
                    risk_score += 15
                    flags.append(f"⚠️ Phishing keyword in image: '{keyword}'")
            
            # Check for URLs in image
            urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+])+', text)
            if urls:
                risk_score += 20
                flags.append(f"🔗 URL found in image: {urls[0]}")
            
            return {
                'extracted_text': text,
                'risk_score': min(risk_score, 100),
                'flags': flags
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_email_headers(self, headers):
        """
        Analyze email headers for spoofing and suspicious patterns.
        """
        risk_score = 0
        flags = []
        
        # Check SPF, DKIM, DMARC
        if 'spf' in headers:
            if 'fail' in headers['spf'].lower():
                risk_score += 30
                flags.append("🚨 SPF check failed - sender may be spoofed")
        
        if 'dkim' in headers:
            if 'fail' in headers['dkim'].lower():
                risk_score += 25
                flags.append("⚠️ DKIM verification failed")
        
        if 'dmarc' in headers:
            if 'fail' in headers['dmarc'].lower():
                risk_score += 25
                flags.append("⚠️ DMARC check failed")
        
        # Check for mismatched From/Reply-To
        if 'from' in headers and 'reply-to' in headers:
            from_domain = self._extract_domain(headers['from'])
            reply_domain = self._extract_domain(headers['reply-to'])
            
            if from_domain != reply_domain:
                risk_score += 20
                flags.append(f"⚠️ From domain ({from_domain}) differs from Reply-To ({reply_domain})")
        
        # Check for suspicious received headers (multiple hops through unusual countries)
        if 'received' in headers:
            received = headers['received']
            if isinstance(received, list) and len(received) > 5:
                risk_score += 10
                flags.append("⚠️ Email passed through many servers")
        
        # Check for display name spoofing
        if 'from' in headers:
            from_header = headers['from']
            # Check if display name looks like a known brand but email doesn't match
            brands = ['paypal', 'amazon', 'microsoft', 'apple', 'google', 'netflix']
            for brand in brands:
                if brand in from_header.lower():
                    email_part = re.search(r'<(.+?)>', from_header)
                    if email_part and brand not in email_part.group(1).lower():
                        risk_score += 35
                        flags.append(f"🚨 Display name spoofing detected: claims to be {brand}")
        
        return {
            'risk_score': min(risk_score, 100),
            'flags': flags
        }
    
    def analyze_attachment(self, filename, file_content=None):
        """
        Analyze email attachments for malicious indicators.
        """
        risk_score = 0
        flags = []
        
        # Check file extension
        dangerous_extensions = [
            '.exe', '.scr', '.bat', '.cmd', '.com', '.pif',
            '.vbs', '.js', '.jar', '.zip', '.rar', '.7z',
            '.docm', '.xlsm', '.pptm'  # Macro-enabled Office files
        ]
        
        for ext in dangerous_extensions:
            if filename.lower().endswith(ext):
                risk_score += 40
                flags.append(f"🚨 Dangerous file type: {ext}")
                break
        
        # Check for double extensions (e.g., invoice.pdf.exe)
        if filename.count('.') > 1:
            risk_score += 25
            flags.append("⚠️ Double file extension detected")
        
        # Check for suspicious filenames
        suspicious_names = [
            'invoice', 'receipt', 'payment', 'statement', 'document',
            'urgent', 'important', 'confidential', 'secure'
        ]
        
        filename_lower = filename.lower()
        for name in suspicious_names:
            if name in filename_lower:
                risk_score += 10
                flags.append(f"⚠️ Suspicious filename pattern: '{name}'")
                break
        
        return {
            'risk_score': min(risk_score, 100),
            'flags': flags
        }
    
    def analyze_html(self, html_content):
        """
        Analyze HTML email content for phishing indicators.
        """
        risk_score = 0
        flags = []
        
        # Check for hidden text (white text on white background)
        if re.search(r'color:\s*#?fff|color:\s*white', html_content, re.IGNORECASE):
            risk_score += 15
            flags.append("⚠️ Hidden text detected")
        
        # Check for suspicious JavaScript
        if '<script' in html_content.lower():
            risk_score += 25
            flags.append("⚠️ JavaScript in email (unusual)")
        
        # Check for forms (credential harvesting)
        if '<form' in html_content.lower():
            risk_score += 30
            flags.append("🚨 Form detected - possible credential harvesting")
        
        # Check for iframe (embedding external content)
        if '<iframe' in html_content.lower():
            risk_score += 20
            flags.append("⚠️ Iframe detected")
        
        # Check for link text mismatch (display text vs actual URL)
        links = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>([^<]+)</a>', html_content, re.IGNORECASE)
        for url, text in links:
            if 'http' in text.lower() and text.lower() not in url.lower():
                risk_score += 25
                flags.append(f"🚨 Link text mismatch: shows '{text}' but links to '{url}'")
        
        return {
            'risk_score': min(risk_score, 100),
            'flags': flags
        }
    
    def _extract_domain(self, email):
        """Extract domain from email address."""
        match = re.search(r'@([a-zA-Z0-9.-]+)', email)
        return match.group(1) if match else ''


# Usage example
if __name__ == "__main__":
    analyzer = MultiModalAnalyzer()
    
    # Test email header analysis
    headers = {
        'from': 'PayPal Security <noreply@suspicious-domain.com>',
        'reply-to': 'attacker@evil.com',
        'spf': 'fail'
    }
    
    result = analyzer.analyze_email_headers(headers)
    print(f"Risk Score: {result['risk_score']}")
    print(f"Flags: {result['flags']}")

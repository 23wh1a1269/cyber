"""
Domain reputation and threat intelligence integration.
Checks domains against multiple security databases.
"""

import requests
import socket
from datetime import datetime
from urllib.parse import urlparse

class DomainReputationChecker:
    """
    Check domain reputation using multiple sources:
    - WHOIS age
    - VirusTotal
    - Google Safe Browsing
    - PhishTank
    - URLhaus
    """
    
    def __init__(self, virustotal_api_key=None, google_api_key=None):
        self.vt_api_key = virustotal_api_key
        self.google_api_key = google_api_key
    
    def check_domain(self, url):
        """
        Comprehensive domain reputation check.
        Returns: dict with reputation scores and flags
        """
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        
        results = {
            'domain': domain,
            'risk_score': 0,
            'flags': [],
            'age_days': None,
            'is_malicious': False
        }
        
        # Check domain age
        age = self.check_domain_age(domain)
        if age is not None:
            results['age_days'] = age
            if age < 30:
                results['risk_score'] += 30
                results['flags'].append(f"⚠️ Very new domain ({age} days old)")
            elif age < 180:
                results['risk_score'] += 15
                results['flags'].append(f"⚠️ Recently created domain ({age} days)")
        
        # Check VirusTotal
        vt_result = self.check_virustotal(url)
        if vt_result:
            results['risk_score'] += vt_result['score']
            results['flags'].extend(vt_result['flags'])
            if vt_result['malicious']:
                results['is_malicious'] = True
        
        # Check Google Safe Browsing
        gsb_result = self.check_google_safe_browsing(url)
        if gsb_result:
            results['risk_score'] += 50
            results['flags'].append("🚨 Flagged by Google Safe Browsing")
            results['is_malicious'] = True
        
        # Check PhishTank
        pt_result = self.check_phishtank(url)
        if pt_result:
            results['risk_score'] += 50
            results['flags'].append("🚨 Listed in PhishTank database")
            results['is_malicious'] = True
        
        return results
    
    def check_domain_age(self, domain):
        """Check domain registration age using WHOIS."""
        try:
            import whois
            w = whois.whois(domain)
            if w.creation_date:
                creation = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
                age = (datetime.now() - creation).days
                return age
        except:
            pass
        return None
    
    def check_virustotal(self, url):
        """Check URL against VirusTotal database."""
        if not self.vt_api_key:
            return None
        
        try:
            import hashlib
            import base64
            
            # VirusTotal API v3
            url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
            headers = {"x-apikey": self.vt_api_key}
            
            response = requests.get(
                f"https://www.virustotal.com/api/v3/urls/{url_id}",
                headers=headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                stats = data['data']['attributes']['last_analysis_stats']
                malicious = stats.get('malicious', 0)
                suspicious = stats.get('suspicious', 0)
                
                result = {
                    'score': 0,
                    'flags': [],
                    'malicious': False
                }
                
                if malicious > 0:
                    result['score'] = min(malicious * 10, 50)
                    result['flags'].append(f"🚨 {malicious} security vendors flagged as malicious")
                    result['malicious'] = True
                
                if suspicious > 0:
                    result['score'] += min(suspicious * 5, 20)
                    result['flags'].append(f"⚠️ {suspicious} vendors flagged as suspicious")
                
                return result
        except:
            pass
        
        return None
    
    def check_google_safe_browsing(self, url):
        """Check against Google Safe Browsing API."""
        if not self.google_api_key:
            return False
        
        try:
            api_url = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={self.google_api_key}"
            
            payload = {
                "client": {
                    "clientId": "phishguard-ai",
                    "clientVersion": "1.0.0"
                },
                "threatInfo": {
                    "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
                    "platformTypes": ["ANY_PLATFORM"],
                    "threatEntryTypes": ["URL"],
                    "threatEntries": [{"url": url}]
                }
            }
            
            response = requests.post(api_url, json=payload, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                return 'matches' in data
        except:
            pass
        
        return False
    
    def check_phishtank(self, url):
        """Check against PhishTank database."""
        try:
            import hashlib
            
            # PhishTank API (requires API key for full access)
            # Using public checkurl endpoint
            api_url = "http://checkurl.phishtank.com/checkurl/"
            
            data = {
                'url': url,
                'format': 'json'
            }
            
            response = requests.post(api_url, data=data, timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                return result.get('results', {}).get('in_database', False)
        except:
            pass
        
        return False
    
    def check_urlhaus(self, url):
        """Check against URLhaus (abuse.ch) database."""
        try:
            api_url = "https://urlhaus-api.abuse.ch/v1/url/"
            
            data = {'url': url}
            response = requests.post(api_url, data=data, timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                return result.get('query_status') == 'ok'
        except:
            pass
        
        return False


# Usage example
if __name__ == "__main__":
    checker = DomainReputationChecker()
    
    # Test with a URL
    result = checker.check_domain("http://bit.ly/test")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Flags: {result['flags']}")

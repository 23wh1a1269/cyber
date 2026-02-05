"""
Behavioral analysis for sender patterns and anomaly detection.
"""

from datetime import datetime, timedelta
from collections import defaultdict
import json

class BehavioralAnalyzer:
    """
    Analyze sender behavior patterns:
    - Email frequency
    - Timing anomalies
    - Sender reputation
    - Communication patterns
    """
    
    def __init__(self, history_file='sender_history.json'):
        self.history_file = history_file
        self.sender_history = self._load_history()
    
    def _load_history(self):
        """Load sender history from file."""
        try:
            with open(self.history_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_history(self):
        """Save sender history to file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.sender_history, f)
        except:
            pass
    
    def analyze_sender(self, sender_email, message_time=None):
        """
        Analyze sender behavior for anomalies.
        """
        if message_time is None:
            message_time = datetime.now()
        
        risk_score = 0
        flags = []
        
        # Get sender history
        if sender_email not in self.sender_history:
            # First time sender
            risk_score += 15
            flags.append("⚠️ First time sender - no history available")
            
            self.sender_history[sender_email] = {
                'first_seen': message_time.isoformat(),
                'message_count': 1,
                'message_times': [message_time.isoformat()],
                'reputation_score': 50  # Neutral
            }
        else:
            history = self.sender_history[sender_email]
            
            # Check message frequency
            recent_messages = [
                datetime.fromisoformat(t) 
                for t in history['message_times'][-10:]  # Last 10 messages
            ]
            
            # Detect spam-like frequency (multiple messages in short time)
            if len(recent_messages) >= 3:
                time_diffs = [
                    (recent_messages[i] - recent_messages[i-1]).total_seconds()
                    for i in range(1, len(recent_messages))
                ]
                avg_diff = sum(time_diffs) / len(time_diffs)
                
                if avg_diff < 300:  # Less than 5 minutes between messages
                    risk_score += 25
                    flags.append("🚨 Unusual message frequency - possible spam")
            
            # Check for unusual timing (e.g., 3 AM messages)
            hour = message_time.hour
            if hour < 6 or hour > 22:
                risk_score += 10
                flags.append(f"⚠️ Unusual send time: {hour}:00")
            
            # Check sender reputation
            reputation = history.get('reputation_score', 50)
            if reputation < 30:
                risk_score += 30
                flags.append("🚨 Low sender reputation score")
            elif reputation < 50:
                risk_score += 15
                flags.append("⚠️ Below average sender reputation")
            
            # Update history
            history['message_count'] += 1
            history['message_times'].append(message_time.isoformat())
            
            # Keep only last 50 messages
            if len(history['message_times']) > 50:
                history['message_times'] = history['message_times'][-50:]
        
        self._save_history()
        
        return {
            'risk_score': min(risk_score, 100),
            'flags': flags,
            'sender_reputation': self.sender_history[sender_email].get('reputation_score', 50)
        }
    
    def update_reputation(self, sender_email, is_phishing):
        """
        Update sender reputation based on user feedback.
        """
        if sender_email in self.sender_history:
            current = self.sender_history[sender_email].get('reputation_score', 50)
            
            if is_phishing:
                # Decrease reputation significantly
                self.sender_history[sender_email]['reputation_score'] = max(0, current - 30)
            else:
                # Increase reputation slightly
                self.sender_history[sender_email]['reputation_score'] = min(100, current + 5)
            
            self._save_history()
    
    def analyze_network_pattern(self, sender_email, recipient_email):
        """
        Analyze communication network patterns.
        Detect if sender typically communicates with recipient.
        """
        risk_score = 0
        flags = []
        
        # Check if this is a known communication pair
        pair_key = f"{sender_email}:{recipient_email}"
        
        if pair_key not in self.sender_history:
            risk_score += 20
            flags.append("⚠️ No previous communication history with this sender")
            
            self.sender_history[pair_key] = {
                'first_contact': datetime.now().isoformat(),
                'message_count': 1
            }
        else:
            # Known contact - lower risk
            risk_score -= 10
            flags.append("✅ Known contact - previous communication exists")
            
            self.sender_history[pair_key]['message_count'] += 1
        
        self._save_history()
        
        return {
            'risk_score': max(0, risk_score),
            'flags': flags
        }
    
    def detect_anomalies(self, sender_email, message_features):
        """
        Detect behavioral anomalies based on sender's typical patterns.
        """
        risk_score = 0
        flags = []
        
        if sender_email not in self.sender_history:
            return {'risk_score': 0, 'flags': []}
        
        history = self.sender_history[sender_email]
        
        # Compare message characteristics with sender's typical behavior
        # (This would require storing more detailed message features)
        
        # Example: Check if message length is unusual for this sender
        if 'avg_message_length' in history:
            current_length = message_features.get('length', 0)
            avg_length = history['avg_message_length']
            
            if current_length > avg_length * 3:
                risk_score += 15
                flags.append("⚠️ Message unusually long for this sender")
            elif current_length < avg_length * 0.3:
                risk_score += 10
                flags.append("⚠️ Message unusually short for this sender")
        
        return {
            'risk_score': min(risk_score, 100),
            'flags': flags
        }


# Usage example
if __name__ == "__main__":
    analyzer = BehavioralAnalyzer()
    
    # Analyze a sender
    result = analyzer.analyze_sender("suspicious@example.com")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Flags: {result['flags']}")
    
    # Update reputation after user reports phishing
    analyzer.update_reputation("suspicious@example.com", is_phishing=True)

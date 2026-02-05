"""
Continuous learning system with feedback loop and model retraining.
"""

import json
from datetime import datetime
import os

class ContinuousLearningSystem:
    """
    Implement continuous learning:
    - Collect user feedback
    - Store misclassifications
    - Trigger model retraining
    - A/B test new models
    """
    
    def __init__(self, feedback_file='feedback.json', retrain_threshold=100):
        self.feedback_file = feedback_file
        self.retrain_threshold = retrain_threshold
        self.feedback_data = self._load_feedback()
    
    def _load_feedback(self):
        """Load feedback data from file."""
        try:
            with open(self.feedback_file, 'r') as f:
                return json.load(f)
        except:
            return {
                'correct_predictions': [],
                'false_positives': [],
                'false_negatives': [],
                'total_feedback': 0
            }
    
    def _save_feedback(self):
        """Save feedback data to file."""
        try:
            with open(self.feedback_file, 'w') as f:
                json.dump(self.feedback_data, f, indent=2)
        except Exception as e:
            print(f"Error saving feedback: {e}")
    
    def record_feedback(self, text, predicted_label, actual_label, risk_score):
        """
        Record user feedback on prediction.
        
        Args:
            text: The analyzed message
            predicted_label: What the model predicted (0=safe, 1=phishing)
            actual_label: What the user confirmed (0=safe, 1=phishing)
            risk_score: The risk score given
        """
        feedback_entry = {
            'text': text,
            'predicted': predicted_label,
            'actual': actual_label,
            'risk_score': risk_score,
            'timestamp': datetime.now().isoformat()
        }
        
        # Categorize feedback
        if predicted_label == actual_label:
            self.feedback_data['correct_predictions'].append(feedback_entry)
        elif predicted_label == 1 and actual_label == 0:
            # False positive (predicted phishing, but was safe)
            self.feedback_data['false_positives'].append(feedback_entry)
        elif predicted_label == 0 and actual_label == 1:
            # False negative (predicted safe, but was phishing) - CRITICAL
            self.feedback_data['false_negatives'].append(feedback_entry)
        
        self.feedback_data['total_feedback'] += 1
        self._save_feedback()
        
        # Check if retraining is needed
        if self.feedback_data['total_feedback'] % self.retrain_threshold == 0:
            self._trigger_retraining()
        
        return {
            'feedback_recorded': True,
            'total_feedback': self.feedback_data['total_feedback'],
            'retrain_needed': self.feedback_data['total_feedback'] % self.retrain_threshold == 0
        }
    
    def _trigger_retraining(self):
        """
        Trigger model retraining with new feedback data.
        """
        print(f"\n🔄 Retraining triggered after {self.feedback_data['total_feedback']} feedback entries")
        
        # Prepare training data from feedback
        training_texts = []
        training_labels = []
        
        # Add false negatives (high priority - we missed these)
        for entry in self.feedback_data['false_negatives']:
            training_texts.append(entry['text'])
            training_labels.append(1)  # Phishing
        
        # Add false positives (to reduce over-detection)
        for entry in self.feedback_data['false_positives']:
            training_texts.append(entry['text'])
            training_labels.append(0)  # Safe
        
        # Add some correct predictions for balance
        for entry in self.feedback_data['correct_predictions'][-50:]:
            training_texts.append(entry['text'])
            training_labels.append(entry['actual'])
        
        if len(training_texts) > 0:
            print(f"📊 Retraining with {len(training_texts)} samples")
            print(f"   - False negatives: {len(self.feedback_data['false_negatives'])}")
            print(f"   - False positives: {len(self.feedback_data['false_positives'])}")
            
            # Call retraining function
            self._retrain_model(training_texts, training_labels)
    
    def _retrain_model(self, texts, labels):
        """
        Retrain the model with new data.
        """
        try:
            from ml.train_model import train_model
            import pandas as pd
            
            # Create temporary dataset
            df = pd.DataFrame({'text': texts, 'label': labels})
            
            # Save to temporary file
            temp_file = 'temp_feedback_data.csv'
            df.to_csv(temp_file, index=False)
            
            # Retrain model
            print("🤖 Starting model retraining...")
            train_model()
            
            # Clean up
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            print("✅ Model retrained successfully")
            
            # Archive old feedback
            self._archive_feedback()
            
        except Exception as e:
            print(f"❌ Retraining failed: {e}")
    
    def _archive_feedback(self):
        """Archive processed feedback and reset counters."""
        archive_file = f"feedback_archive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(archive_file, 'w') as f:
                json.dump(self.feedback_data, f, indent=2)
            
            # Reset feedback data
            self.feedback_data = {
                'correct_predictions': [],
                'false_positives': [],
                'false_negatives': [],
                'total_feedback': 0
            }
            self._save_feedback()
            
            print(f"📦 Feedback archived to {archive_file}")
        except Exception as e:
            print(f"Warning: Could not archive feedback: {e}")
    
    def get_model_performance(self):
        """
        Calculate current model performance metrics.
        """
        total = self.feedback_data['total_feedback']
        if total == 0:
            return None
        
        correct = len(self.feedback_data['correct_predictions'])
        fp = len(self.feedback_data['false_positives'])
        fn = len(self.feedback_data['false_negatives'])
        
        accuracy = correct / total if total > 0 else 0
        
        # Precision: Of all predicted phishing, how many were correct?
        predicted_phishing = correct + fp  # Assuming correct includes true positives
        precision = correct / predicted_phishing if predicted_phishing > 0 else 0
        
        # Recall: Of all actual phishing, how many did we catch?
        actual_phishing = correct + fn
        recall = correct / actual_phishing if actual_phishing > 0 else 0
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'total_feedback': total,
            'false_positives': fp,
            'false_negatives': fn
        }


# Usage example
if __name__ == "__main__":
    learning_system = ContinuousLearningSystem(retrain_threshold=10)
    
    # Simulate user feedback
    learning_system.record_feedback(
        text="URGENT! Your account will be suspended!",
        predicted_label=1,  # Predicted phishing
        actual_label=1,     # User confirmed phishing
        risk_score=85
    )
    
    # Get performance metrics
    performance = learning_system.get_model_performance()
    if performance:
        print(f"\n📊 Model Performance:")
        print(f"   Accuracy: {performance['accuracy']:.2%}")
        print(f"   Precision: {performance['precision']:.2%}")
        print(f"   Recall: {performance['recall']:.2%}")

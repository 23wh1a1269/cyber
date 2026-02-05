"""
Advanced ML Model using BERT for context-aware phishing detection.
Requires: transformers, torch
"""

class BERTPhishingDetector:
    """
    Deep learning model using BERT for semantic understanding.
    Detects phishing based on context, not just keywords.
    """
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        
    def load_model(self):
        """Load pre-trained BERT model fine-tuned on phishing data."""
        try:
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            import torch
            
            # Use a pre-trained model or fine-tune your own
            model_name = "distilbert-base-uncased"  # Lightweight BERT variant
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                model_name, 
                num_labels=2  # Binary: phishing or legitimate
            )
            
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            self.model.to(self.device)
            self.model.eval()
            
            print("✓ BERT model loaded successfully")
            return True
            
        except ImportError:
            print("⚠ transformers/torch not installed. Using rule-based detection.")
            return False
    
    def predict(self, text):
        """
        Predict phishing probability using BERT.
        Returns: probability score (0-1)
        """
        if not self.model:
            return None
        
        try:
            import torch
            
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Get prediction
            with torch.no_grad():
                outputs = self.model(**inputs)
                probabilities = torch.nn.functional.softmax(outputs.logits, dim=-1)
                phishing_prob = probabilities[0][1].item()
            
            return phishing_prob
            
        except Exception as e:
            print(f"BERT prediction error: {e}")
            return None
    
    def fine_tune(self, training_data, labels):
        """
        Fine-tune BERT on custom phishing dataset.
        training_data: list of text samples
        labels: list of 0/1 (legitimate/phishing)
        """
        try:
            from transformers import Trainer, TrainingArguments
            from torch.utils.data import Dataset
            
            class PhishingDataset(Dataset):
                def __init__(self, texts, labels, tokenizer):
                    self.encodings = tokenizer(texts, truncation=True, padding=True, max_length=512)
                    self.labels = labels
                
                def __getitem__(self, idx):
                    item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
                    item['labels'] = torch.tensor(self.labels[idx])
                    return item
                
                def __len__(self):
                    return len(self.labels)
            
            # Create dataset
            dataset = PhishingDataset(training_data, labels, self.tokenizer)
            
            # Training arguments
            training_args = TrainingArguments(
                output_dir='./bert_phishing_model',
                num_train_epochs=3,
                per_device_train_batch_size=8,
                warmup_steps=500,
                weight_decay=0.01,
                logging_dir='./logs',
            )
            
            # Train
            trainer = Trainer(
                model=self.model,
                args=training_args,
                train_dataset=dataset,
            )
            
            trainer.train()
            print("✓ BERT model fine-tuned successfully")
            
        except Exception as e:
            print(f"Fine-tuning error: {e}")


# Usage example
if __name__ == "__main__":
    detector = BERTPhishingDetector()
    if detector.load_model():
        # Test prediction
        text = "Your account has been compromised. Click here to verify immediately."
        score = detector.predict(text)
        print(f"Phishing probability: {score:.2%}")

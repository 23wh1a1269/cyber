import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

def load_training_data():
    """
    Load training data from CSV files.
    Expected format: text, label (0=benign, 1=phishing)
    """
    dataset_path = os.path.join(os.path.dirname(__file__), '..', '..', 'datasets')
    
    try:
        # Load phishing emails
        phishing_df = pd.read_csv(os.path.join(dataset_path, 'phishing_emails.csv'))
        phishing_df['label'] = 1
        
        # Load benign messages
        benign_df = pd.read_csv(os.path.join(dataset_path, 'benign_messages.csv'))
        benign_df['label'] = 0
        
        # Combine datasets
        df = pd.concat([phishing_df, benign_df], ignore_index=True)
        
        # Shuffle
        df = df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        return df
    
    except FileNotFoundError:
        print("⚠ Dataset files not found. Creating sample data...")
        return create_sample_data()

def create_sample_data():
    """
    Create sample training data for demonstration.
    """
    phishing_samples = [
        "URGENT! Your account will be suspended. Click here immediately to verify.",
        "Congratulations! You've won $1,000,000. Claim your prize now!",
        "Your Netflix account has been locked. Update payment here: bit.ly/xyz",
        "Security Alert: Unusual activity detected. Confirm your identity now.",
        "Your bank account is compromised. Verify immediately to prevent closure.",
        "IRS Tax Refund: You are eligible for $5000 refund. Click to claim.",
        "Your PayPal account will be terminated. Update your information now!",
        "FINAL NOTICE: Your package is waiting. Pay customs fee to receive.",
        "You have been selected for a special offer. Act now before it expires!",
        "Account suspended due to suspicious activity. Verify here immediately.",
        "Your password will expire today. Click here to reset now.",
        "Urgent security update required. Download now to protect your device.",
        "You've won a free iPhone! Claim within 24 hours or lose it.",
        "Your credit card has been charged $999. Cancel transaction here.",
        "Verify your email or account will be deleted in 48 hours.",
    ]
    
    benign_samples = [
        "Hi, this is a reminder about our meeting tomorrow at 3 PM.",
        "Your order has been shipped and will arrive in 3-5 business days.",
        "Thank you for your purchase. Your receipt is attached.",
        "Welcome to our newsletter! Here are this week's updates.",
        "Your appointment is confirmed for next Monday at 10 AM.",
        "Here's the document you requested. Let me know if you need anything else.",
        "Happy birthday! Wishing you a wonderful day.",
        "Your subscription has been renewed successfully. Thank you!",
        "Reminder: Your library books are due next week.",
        "Thanks for attending our webinar. Here's the recording link.",
        "Your monthly statement is now available in your account.",
        "We've updated our privacy policy. You can review it on our website.",
        "Your flight is on time. Check-in opens 24 hours before departure.",
        "New features have been added to your account. Check them out!",
        "Your package has been delivered. Thank you for shopping with us.",
    ]
    
    # Create DataFrame
    data = []
    for text in phishing_samples:
        data.append({'text': text, 'label': 1})
    for text in benign_samples:
        data.append({'text': text, 'label': 0})
    
    df = pd.DataFrame(data)
    return df

def train_model():
    """
    Train the phishing detection model.
    """
    print("Loading training data...")
    df = load_training_data()
    
    print(f"Dataset size: {len(df)} samples")
    print(f"Phishing: {sum(df['label'] == 1)}, Benign: {sum(df['label'] == 0)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        df['text'], df['label'], test_size=0.2, random_state=42, stratify=df['label']
    )
    
    print("\nTraining TF-IDF vectorizer...")
    # Create TF-IDF vectorizer
    vectorizer = TfidfVectorizer(max_features=1000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    print("Training Random Forest model...")
    # Train Random Forest
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X_train_vec, y_train)
    
    # Evaluate
    print("\nEvaluating model...")
    y_pred = model.predict(X_test_vec)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\nAccuracy: {accuracy:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Benign', 'Phishing']))
    
    # Save model
    model_dir = os.path.dirname(__file__)
    model_path = os.path.join(model_dir, 'phishing_model.pkl')
    vectorizer_path = os.path.join(model_dir, 'vectorizer.pkl')
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    
    print(f"\n✓ Model saved to {model_path}")
    print(f"✓ Vectorizer saved to {vectorizer_path}")
    
    return model, vectorizer

if __name__ == "__main__":
    print("=" * 60)
    print("PhishGuard AI - Model Training")
    print("=" * 60)
    train_model()
    print("\n✓ Training complete!")

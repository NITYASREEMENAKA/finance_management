import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

def train_categorizer(data_path='../../data/synthetic_transactions.csv', model_path='categorizer.pkl'):
    # Adjust path if run from project root
    if not os.path.exists(data_path):
        data_path = 'data/synthetic_transactions.csv'
        model_path = 'backend/models/categorizer.pkl'

    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)

    # We use Merchant and Description to predict Category
    df['text'] = df['Merchant'] + " " + df['Description']
    X = df['text']
    y = df['Category']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Create a pipeline
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', ngram_range=(1, 2))),
        ('clf', LogisticRegression(random_state=42, max_iter=200))
    ])

    print("Training model...")
    pipeline.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = pipeline.predict(X_test)
    print(classification_report(y_test, y_pred))

    # Ensure models directory exists
    os.makedirs(os.path.dirname(model_path) if os.path.dirname(model_path) else '.', exist_ok=True)
    
    print(f"Saving model to {model_path}...")
    with open(model_path, 'wb') as f:
        pickle.dump(pipeline, f)
    
    print("Done!")

if __name__ == "__main__":
    train_categorizer()

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import os
import pickle
import json
from datetime import datetime
import uuid
import pytesseract
from PIL import Image
import re

app = Flask(__name__)
CORS(app)

DATA_FILE = 'data/synthetic_transactions.csv'
GOALS_FILE = 'data/user_goals.json'
MODEL_PATH = 'backend/models/categorizer.pkl'
FORECAST_PATH = 'backend/models/forecasts.json'

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=['TransactionID', 'Date', 'Amount', 'Merchant', 'Description', 'Category'])

def save_data(df):
    os.makedirs(os.path.dirname(DATA_FILE) if os.path.dirname(DATA_FILE) else '.', exist_ok=True)
    df.to_csv(DATA_FILE, index=False)

def load_goals():
    if os.path.exists(GOALS_FILE):
        with open(GOALS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_goals(goals):
    os.makedirs(os.path.dirname(GOALS_FILE) if os.path.dirname(GOALS_FILE) else '.', exist_ok=True)
    with open(GOALS_FILE, 'w') as f:
        json.dump(goals, f, indent=4)

@app.route('/api/add-expense', methods=['POST'])
def add_expense():
    data = request.json
    amount = float(data.get('amount', 0))
    merchant = data.get('merchant', '')
    description = data.get('description', '')
    
    # ML Categorization
    category = "Other"
    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                model = pickle.load(f)
            text_feat = f"{merchant} {description}"
            category = model.predict([text_feat])[0]
        except Exception as e:
            print("Categorization error:", e)
    
    df = load_data()
    new_tx = {
        'TransactionID': str(uuid.uuid4()),
        'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'Amount': amount,
        'Merchant': merchant,
        'Description': description,
        'Category': category
    }
    
    df = pd.concat([df, pd.DataFrame([new_tx])], ignore_index=True)
    save_data(df)
    
    return jsonify({"success": True, "transaction": new_tx})

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    df = load_data()
    # Apply optional filters
    category = request.args.get('category')
    if category:
        df = df[df['Category'] == category]
        
    transactions = df.to_dict('records')
    # Default to returning the latest 100
    transactions = sorted(transactions, key=lambda x: x['Date'], reverse=True)[:100]
    return jsonify(transactions)

@app.route('/api/budget-forecast', methods=['GET'])
def get_budget_forecast():
    if os.path.exists(FORECAST_PATH):
        with open(FORECAST_PATH, 'r') as f:
            forecasts = json.load(f)
        return jsonify(forecasts)
    return jsonify({})

@app.route('/api/savings-suggestions', methods=['GET'])
def get_savings_suggestions():
    df = load_data()
    if len(df) == 0:
        return jsonify({"advice": ["Add more transactions to get personalized advice."]})
    
    suggestions = []
    
    # Simple rule-based suggestions
    category_totals = df.groupby('Category')['Amount'].sum()
    total_spent = category_totals.sum()
    
    if total_spent > 0:
        if 'Food & Dining' in category_totals and category_totals['Food & Dining'] > total_spent * 0.3:
            suggestions.append("You spend a high percentage of your budget on Food & Dining. Consider cooking at home to save money.")
        
        if 'Subscriptions' in category_totals and category_totals['Subscriptions'] > total_spent * 0.1:
            suggestions.append("Subscription costs are adding up. Review your active subscriptions to see if you can cancel unused ones.")
            
        if 'Shopping' in category_totals and category_totals['Shopping'] > total_spent * 0.25:
            suggestions.append("Shopping expenses are quite high. Try the 30-day wait rule before buying non-essential items.")
            
    if not suggestions:
        suggestions.append("Your spending looks balanced across categories. Keep it up!")
        
    return jsonify({"advice": suggestions})

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    query = data.get('query', '').lower()
    df = load_data()
    
    # Very basic natural language matching
    if 'total spent' in query:
        total = df['Amount'].sum()
        reply = f"You have spent a total of ₹{total:.2f} across all stored transactions."
    elif 'food' in query:
        food_spent = df[df['Category'] == 'Food & Dining']['Amount'].sum()
        reply = f"You've spent ₹{food_spent:.2f} on Food & Dining."
    elif 'biggest expense' in query:
        max_exp = df.loc[df['Amount'].idxmax()]
        reply = f"Your biggest expense was ₹{max_exp['Amount']:.2f} for {max_exp['Merchant']} on {max_exp['Date']}."
    else:
        reply = "I'm a simple assistant. You can ask me about 'total spent', 'food' spending, or 'biggest expense'."
        
    return jsonify({"reply": reply})

@app.route('/api/goals', methods=['GET', 'POST'])
def goals():
    if request.method == 'GET':
        return jsonify(load_goals())
    elif request.method == 'POST':
        data = request.json
        goals = load_goals()
        new_goal = {
            'id': str(uuid.uuid4()),
            'name': data.get('name'),
            'target_amount': float(data.get('target_amount', 0)),
            'saved_amount': float(data.get('saved_amount', 0)),
            'deadline': data.get('deadline')
        }
        goals.append(new_goal)
        save_goals(goals)
        return jsonify({"success": True, "goal": new_goal})

@app.route('/api/scan-receipt', methods=['POST'])
def scan_receipt():
    if 'receipt' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['receipt']
    try:
        img = Image.open(file.stream)
        text = pytesseract.image_to_string(img)
        
        # Simple extraction heuristics
        amounts = re.findall(r'\b\d+\.\d{2}\b', text)
        max_amount = max([float(a) for a in amounts]) if amounts else 0.0
        
        merchant = ""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if lines:
            merchant = lines[0][:50] # Best guess
            
        return jsonify({
            "success": True,
            "extracted_data": {
                "amount": max_amount,
                "merchant": merchant,
                "raw_text": text[:200]
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

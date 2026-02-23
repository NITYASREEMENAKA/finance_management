# AI Personal Finance Advisor

A comprehensive portfolio project demonstrating data processing, machine learning, and full-stack development using HTML, CSS, JavaScript, and Python (Flask).

## Features
- Smart Expense Categorization (NLP)
- Predictive Budgeting (Time-series forecasting)
- Personalized Saving Suggestions
- Conversational Financial Assistant
- Receipt Scanning (OCR)
- Subscription Tracker
- Gamified Goal Tracking

## Setup
1. Create a virtual environment: `python -m venv venv`
2. Activate it: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
3. Install dependencies: `pip install -r backend/requirements.txt`
4. Generate synthetic data: `python backend/utils/generate_data.py`
5. Train models: `python backend/models/train_categorizer.py`
6. Run Flask backend: `python backend/app.py`
7. Open `frontend/index.html` in your browser.

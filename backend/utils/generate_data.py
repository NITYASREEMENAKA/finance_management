import os
import csv
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

CATEGORIES = {
    'Food & Dining': ['Swiggy', 'Zomato', 'Starbucks', 'McDonalds', 'Dominos', 'KFC'],
    'Fuel': ['Shell', 'IndianOil', 'Bharat Petroleum', 'HP Petrol Pump'],
    'Entertainment': ['BookMyShow', 'PVR Cinemas', 'INOX'],
    'Utilities': ['Electricity Board', 'Water Authority', 'Airtel Broadband', 'Jio Postpaid', 'Gas Agency'],
    'Shopping': ['Amazon', 'Flipkart', 'Myntra', 'Nykaa', 'Reliance Digital'],
    'Subscriptions': ['Netflix', 'Amazon Prime', 'Spotify', 'Gym Membership', 'Hotstar'],
    'Other': ['Pharmacy', 'Uber', 'Ola', 'Local Vendor', 'Hardware Store']
}

DESCRIPTIONS = {
    'Food & Dining': ['Lunch order', 'Dinner delivery', 'Coffee and snacks', 'Weekend dinner', 'Fast food'],
    'Fuel': ['Petrol refill', 'Diesel for car', 'Fuel top-up'],
    'Entertainment': ['Movie tickets', 'Concert pass', 'Weekend movie'],
    'Utilities': ['Monthly electricity bill', 'Water tax', 'Internet plan renewal', 'Mobile bill', 'Cooking gas cylinder'],
    'Shopping': ['Electronics', 'Clothing purchase', 'Groceries online', 'Cosmetics', 'Home appliances'],
    'Subscriptions': ['Monthly streaming subscription', 'Annual membership', 'Music app premium', 'Fitness club fee'],
    'Other': ['Medicines', 'Cab ride', 'Office commute', 'Misc repairs', 'Daily needs']
}

def generate_transactions(num_records=800, output_file='data/synthetic_transactions.csv'):
    # Ensure data directory exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    start_date = datetime.now() - timedelta(days=365)
    
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['TransactionID', 'Date', 'Amount', 'Merchant', 'Description', 'Category'])
        
        for _ in range(num_records):
            category = random.choices(list(CATEGORIES.keys()), 
                                      weights=[25, 10, 10, 15, 20, 10, 10], k=1)[0]
            merchant = random.choice(CATEGORIES[category])
            description = random.choice(DESCRIPTIONS[category])
            
            # Subscriptions typically have exact repeating amounts, but we add some light noise for realism if needed.
            # However, for simplicity, generating random amount based on category.
            if category == 'Food & Dining':
                amount = round(random.uniform(150, 1500), 2)
            elif category == 'Fuel':
                amount = round(random.uniform(500, 3000), 2)
            elif category == 'Entertainment':
                amount = round(random.uniform(300, 2000), 2)
            elif category == 'Utilities':
                amount = round(random.uniform(500, 4000), 2)
            elif category == 'Shopping':
                amount = round(random.uniform(500, 10000), 2)
            elif category == 'Subscriptions':
                # common typical fixed amounts
                amount = random.choice([199.00, 499.00, 999.00, 1499.00])
            else:
                amount = round(random.uniform(50, 2000), 2)

            t_date = fake.date_between(start_date=start_date, end_date='today')
            # add fake time to date
            t_time = fake.time_object()
            dt = datetime.combine(t_date, t_time)
            
            tx_id = fake.uuid4()
            
            writer.writerow([tx_id, dt.strftime("%Y-%m-%d %H:%M:%S"), amount, merchant, description, category])

    print(f"Successfully generated {num_records} transactions in {output_file}")

if __name__ == "__main__":
    generate_transactions()

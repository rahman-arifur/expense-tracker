"""
Populate Test Data for Student Expense Tracker
This script creates a test user and sample transactions
"""
import database as db
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

print("=" * 50)
print("POPULATING TEST DATA")
print("=" * 50)

# Test user credentials
TEST_EMAIL = "test@student.com"
TEST_PASSWORD = "password123"
TEST_USERNAME = "John Student"

print("\n1. Creating test user...")
# Check if user exists
existing_user = db.get_user_by_email(TEST_EMAIL)
if existing_user:
    print(f"   ✓ User already exists: {TEST_EMAIL}")
    user_id = existing_user['id']
else:
    # Create test user
    password_hash = generate_password_hash(TEST_PASSWORD)
    user_id = db.create_user(TEST_USERNAME, TEST_EMAIL, password_hash)
    if user_id:
        print(f"   ✓ Created user: {TEST_EMAIL}")
        print(f"   ✓ Password: {TEST_PASSWORD}")
    else:
        print("   ✗ Failed to create user")
        exit(1)

print("\n2. Setting up accounts...")
accounts = db.get_user_accounts(user_id)
if len(accounts) == 1:
    # Add more accounts
    db.add_account(user_id, "Bank Account", "Bank Account", 1500.00)
    db.add_account(user_id, "E-Wallet", "E-Wallet", 250.00)
    print("   ✓ Created additional accounts")
else:
    print("   ✓ Accounts already exist")

accounts = db.get_user_accounts(user_id)
print(f"   ✓ Total accounts: {len(accounts)}")

print("\n3. Getting categories...")
categories = db.get_user_categories(user_id)
expense_categories = [c for c in categories if c['type'] == 'expense']
income_categories = [c for c in categories if c['type'] == 'income']
print(f"   ✓ Expense categories: {len(expense_categories)}")
print(f"   ✓ Income categories: {len(income_categories)}")

print("\n4. Adding sample transactions...")

# Sample transactions for the last 3 months
today = datetime.now()
transactions_added = 0

# Define sample transactions
sample_data = [
    # This month
    {"days_ago": 1, "category": "Food", "amount": 35.50, "desc": "Lunch at cafeteria", "type": "expense"},
    {"days_ago": 2, "category": "Transport", "amount": 15.00, "desc": "Bus fare", "type": "expense"},
    {"days_ago": 3, "category": "Food", "amount": 42.80, "desc": "Groceries", "type": "expense"},
    {"days_ago": 5, "category": "Entertainment", "amount": 25.00, "desc": "Movie tickets", "type": "expense"},
    {"days_ago": 7, "category": "Study Materials", "amount": 65.00, "desc": "Textbook", "type": "expense"},
    {"days_ago": 8, "category": "Food", "amount": 28.50, "desc": "Restaurant", "type": "expense"},
    {"days_ago": 10, "category": "Part-time Job", "amount": 500.00, "desc": "Weekly paycheck", "type": "income"},
    {"days_ago": 12, "category": "Transport", "amount": 20.00, "desc": "Taxi fare", "type": "expense"},
    {"days_ago": 14, "category": "Food", "amount": 45.20, "desc": "Groceries", "type": "expense"},
    {"days_ago": 15, "category": "Allowance", "amount": 300.00, "desc": "Monthly allowance", "type": "income"},
    {"days_ago": 16, "category": "Entertainment", "amount": 18.00, "desc": "Concert ticket", "type": "expense"},
    {"days_ago": 18, "category": "Food", "amount": 32.00, "desc": "Dinner with friends", "type": "expense"},
    {"days_ago": 20, "category": "Transport", "amount": 12.50, "desc": "Bus pass", "type": "expense"},
    {"days_ago": 22, "category": "Others", "amount": 50.00, "desc": "Haircut", "type": "expense"},
    
    # Last month
    {"days_ago": 35, "category": "Food", "amount": 55.00, "desc": "Groceries", "type": "expense"},
    {"days_ago": 38, "category": "Study Materials", "amount": 85.00, "desc": "Notebook and pens", "type": "expense"},
    {"days_ago": 40, "category": "Part-time Job", "amount": 450.00, "desc": "Weekly paycheck", "type": "income"},
    {"days_ago": 42, "category": "Entertainment", "amount": 30.00, "desc": "Gaming", "type": "expense"},
    {"days_ago": 45, "category": "Allowance", "amount": 300.00, "desc": "Monthly allowance", "type": "income"},
    {"days_ago": 48, "category": "Transport", "amount": 25.00, "desc": "Gas", "type": "expense"},
    {"days_ago": 50, "category": "Food", "amount": 38.50, "desc": "Restaurant", "type": "expense"},
    {"days_ago": 52, "category": "Food", "amount": 48.00, "desc": "Groceries", "type": "expense"},
    
    # 2 months ago
    {"days_ago": 65, "category": "Scholarship", "amount": 1000.00, "desc": "Semester scholarship", "type": "income"},
    {"days_ago": 68, "category": "Study Materials", "amount": 120.00, "desc": "Lab equipment", "type": "expense"},
    {"days_ago": 70, "category": "Food", "amount": 60.00, "desc": "Groceries", "type": "expense"},
    {"days_ago": 72, "category": "Part-time Job", "amount": 500.00, "desc": "Weekly paycheck", "type": "income"},
    {"days_ago": 75, "category": "Entertainment", "amount": 40.00, "desc": "Sports event", "type": "expense"},
    {"days_ago": 78, "category": "Transport", "amount": 30.00, "desc": "Uber rides", "type": "expense"},
    {"days_ago": 80, "category": "Allowance", "amount": 300.00, "desc": "Monthly allowance", "type": "income"},
]

for trans in sample_data:
    # Find category
    cat_name = trans["category"]
    category = next((c for c in categories if c['name'] == cat_name), None)
    
    if not category:
        print(f"   ✗ Category '{cat_name}' not found")
        continue
    
    # Random account
    account = random.choice(accounts)
    
    # Calculate date
    trans_date = (today - timedelta(days=trans["days_ago"])).strftime('%Y-%m-%d')
    
    # Add transaction
    result = db.add_transaction(
        user_id=user_id,
        account_id=account['id'],
        category_id=category['id'],
        amount=trans["amount"],
        transaction_date=trans_date,
        description=trans["desc"]
    )
    
    if result:
        transactions_added += 1
        symbol = "+" if trans["type"] == "income" else "-"
        print(f"   ✓ {symbol}${trans['amount']:.2f} - {trans['category']} - {trans['desc']}")

print(f"\n   ✓ Added {transactions_added} transactions")

print("\n5. Setting up budgets for this month...")
current_month = today.strftime('%Y-%m')

# Set budgets for expense categories
budgets = {
    "Food": 200.00,
    "Transport": 80.00,
    "Study Materials": 150.00,
    "Entertainment": 100.00,
    "Others": 100.00
}

budgets_set = 0
for cat_name, limit in budgets.items():
    category = next((c for c in expense_categories if c['name'] == cat_name), None)
    if category:
        result = db.set_budget(user_id, category['id'], current_month, limit)
        if result:
            budgets_set += 1
            print(f"   ✓ Set ${limit:.2f} budget for {cat_name}")

print(f"\n   ✓ Set {budgets_set} budgets")

print("\n" + "=" * 50)
print("TEST DATA POPULATED SUCCESSFULLY!")
print("=" * 50)
print("\nTest Login Credentials:")
print(f"Email:    {TEST_EMAIL}")
print(f"Password: {TEST_PASSWORD}")
print("\nYou can now:")
print("1. Run the app: python3 app.py")
print("2. Open browser: http://localhost:5000")
print("3. Login with the credentials above")
print("4. Explore all features!")
print("=" * 50)

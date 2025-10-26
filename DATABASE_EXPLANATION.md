# Database.py - Complete Functionality Explanation
## Student Expense Tracker - Database Layer Documentation

---

## 📋 Table of Contents
1. [Overview](#overview)
2. [Database Configuration](#database-configuration)
3. [Connection Management](#connection-management)
4. [User Management Functions](#user-management-functions)
5. [Category Management Functions](#category-management-functions)
6. [Account Management Functions](#account-management-functions)
7. [Transaction Management Functions](#transaction-management-functions)
8. [Budget Management Functions](#budget-management-functions)
9. [Security & Best Practices](#security--best-practices)

---

## Overview

**Purpose:** `database.py` serves as the **Data Access Layer (DAL)** for the Student Expense Tracker application. It abstracts all database operations, providing clean, reusable functions that the Flask application (`app.py`) can call.

**Technology Stack:**
- **PyMySQL**: Python MySQL client library for database connectivity
- **DictCursor**: Returns query results as dictionaries for easier data access
- **Parameterized Queries**: Prevents SQL injection attacks

**Design Pattern:** This follows the **Repository Pattern** - a layer between application logic and data storage that encapsulates data access.

---

## Database Configuration

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '2107062',
    'database': 'expense_tracker',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}
```

**What it does:**
- Stores database connection parameters in a dictionary
- `utf8mb4`: Supports full Unicode including emojis
- `DictCursor`: Returns rows as dictionaries instead of tuples
  - Example: `row['username']` instead of `row[0]`

**Why it matters:**
- Centralized configuration makes it easy to change database credentials
- DictCursor makes code more readable and maintainable

---

## Connection Management

### `get_db_connection()`

```python
def get_db_connection():
    """Create and return a database connection"""
```

**What it does:**
1. Creates a new MySQL connection using the `DB_CONFIG`
2. Returns the connection object if successful
3. Returns `None` and prints error if connection fails

**Usage Pattern:**
```python
conn = get_db_connection()  # Open connection
try:
    with conn.cursor() as cursor:
        cursor.execute(sql)
        result = cursor.fetchone()
finally:
    conn.close()  # Always close connection
```

**Why this pattern:**
- **Connection Pooling**: Each function opens/closes its own connection
- **Error Isolation**: If one query fails, it doesn't affect others
- **Resource Management**: `finally` ensures connections are always closed

---

## User Management Functions

### 1. `get_user_by_email(email)`

**Purpose:** Retrieve user data using their email address (used during login)

**SQL Query:**
```sql
SELECT * FROM users WHERE email = %s
```

**Parameters:**
- `email` (string): User's email address

**Returns:**
- Dictionary with user data: `{'id': 1, 'username': 'John', 'email': 'john@student.com', ...}`
- `None` if user not found

**Use Case:**
```python
user = get_user_by_email('test@student.com')
if user and check_password_hash(user['password_hash'], entered_password):
    # Login successful
```

---

### 2. `get_user_by_id(user_id)`

**Purpose:** Retrieve user data using their ID (used in sessions)

**SQL Query:**
```sql
SELECT * FROM users WHERE id = %s
```

**Parameters:**
- `user_id` (int): User's unique ID

**Returns:**
- Dictionary with user data
- `None` if user not found

**Use Case:**
```python
user = get_user_by_id(session['user_id'])
# Display user profile information
```

---

### 3. `create_user(username, email, password_hash)`

**Purpose:** Create a new user account during registration

**Process:**
1. Insert new user into `users` table
2. Get the auto-generated `user_id`
3. Call `create_default_categories(user_id)` - sets up 8 default categories
4. Call `create_default_account(user_id)` - creates a "Cash" account
5. Return the new `user_id`

**SQL Query:**
```sql
INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)
```

**Transaction Safety:**
- Uses `conn.commit()` to save changes
- Uses `conn.rollback()` on error to undo changes
- Returns `None` if creation fails

**Why default categories & account:**
- **Better UX**: User can start tracking immediately without setup
- **Consistency**: All users have standard categories

---

### 4. `update_user_password(user_id, new_password_hash)`

**Purpose:** Update user's password (used in profile/settings)

**SQL Query:**
```sql
UPDATE users SET password_hash = %s WHERE id = %s
```

**Parameters:**
- `user_id` (int): User's ID
- `new_password_hash` (string): New hashed password from Werkzeug

**Returns:**
- `True` if update successful
- `False` if update fails

**Security Note:** Only the password hash is stored, never plain text!

---

## Category Management Functions

### 5. `create_default_categories(user_id)`

**Purpose:** Set up 8 default categories for new users

**Categories Created:**

| Name | Type | Color Code | Purpose |
|------|------|------------|---------|
| Food | expense | #ff6384 (red) | Meals, snacks |
| Transport | expense | #36a2eb (blue) | Bus, taxi, fuel |
| Study Materials | expense | #ffce56 (yellow) | Books, supplies |
| Entertainment | expense | #4bc0c0 (teal) | Movies, games |
| Others | expense | #9966ff (purple) | Miscellaneous |
| Allowance | income | #4caf50 (green) | Parent money |
| Part-time Job | income | #8bc34a (light green) | Work earnings |
| Scholarship | income | #cddc39 (lime) | Academic grants |

**SQL Query (repeated 8 times):**
```sql
INSERT INTO categories (user_id, name, type, color_code) VALUES (%s, %s, %s, %s)
```

**Why color codes:**
- Used in pie charts and visual displays
- Helps users quickly identify categories

---

### 6. `get_user_categories(user_id, cat_type=None)`

**Purpose:** Retrieve all categories for a user, optionally filtered by type

**Parameters:**
- `user_id` (int): User's ID
- `cat_type` (string, optional): Filter by 'income' or 'expense'

**SQL Queries:**
```sql
-- Without filter:
SELECT * FROM categories WHERE user_id = %s ORDER BY type, name

-- With filter:
SELECT * FROM categories WHERE user_id = %s AND type = %s ORDER BY name
```

**Returns:** List of category dictionaries

**Use Case:**
```python
# Get all categories
all_categories = get_user_categories(user_id)

# Get only expense categories
expense_categories = get_user_categories(user_id, 'expense')
```

---

### 7. `add_category(user_id, name, cat_type, color_code='#6c757d')`

**Purpose:** Create a custom category

**Parameters:**
- `user_id` (int): User's ID
- `name` (string): Category name (e.g., "Gym Membership")
- `cat_type` (string): 'income' or 'expense'
- `color_code` (string): Hex color (defaults to gray)

**SQL Query:**
```sql
INSERT INTO categories (user_id, name, type, color_code) VALUES (%s, %s, %s, %s)
```

**Returns:** 
- New category ID if successful
- `None` if creation fails

---

## Account Management Functions

### 8. `create_default_account(user_id)`

**Purpose:** Create initial "Cash" account for new users

**SQL Query:**
```sql
INSERT INTO accounts (user_id, account_name, account_type, current_balance) 
VALUES (%s, %s, %s, %s)
```

**Default Values:**
- account_name: "Cash"
- account_type: "Cash"
- current_balance: 0.00

---

### 9. `get_user_accounts(user_id)`

**Purpose:** Get all accounts belonging to a user

**SQL Query:**
```sql
SELECT * FROM accounts WHERE user_id = %s ORDER BY account_name
```

**Returns:** List of account dictionaries
```python
[
  {'id': 1, 'account_name': 'Cash', 'current_balance': 1500.00},
  {'id': 2, 'account_name': 'Bank', 'current_balance': 5000.00}
]
```

**Use Case:**
- Display account dropdown in "Add Transaction" form
- Show account balances on dashboard

---

### 10. `add_account(user_id, account_name, account_type, initial_balance=0.00)`

**Purpose:** Create a new account (Bank, E-wallet, etc.)

**Parameters:**
- `user_id` (int): User's ID
- `account_name` (string): E.g., "SBI Bank", "Paytm"
- `account_type` (string): E.g., "Bank", "E-wallet", "Cash"
- `initial_balance` (float): Starting balance (default 0)

**SQL Query:**
```sql
INSERT INTO accounts (user_id, account_name, account_type, current_balance) 
VALUES (%s, %s, %s, %s)
```

---

### 11. `update_account_balance(account_id, amount, operation='add')`

**Purpose:** Adjust account balance (add or subtract money)

**Parameters:**
- `account_id` (int): Which account to update
- `amount` (float): How much money
- `operation` (string): 'add' or 'subtract'

**SQL Queries:**
```sql
-- Add money:
UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s

-- Subtract money:
UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s
```

**Why this function:**
- Atomic operation: Balance update happens in one SQL statement
- Prevents race conditions in concurrent environments

---

### 12. `get_total_balance(user_id)`

**Purpose:** Calculate total balance across all accounts

**SQL Query:**
```sql
SELECT SUM(current_balance) as total FROM accounts WHERE user_id = %s
```

**Returns:** 
- Float value (total of all account balances)
- 0.00 if no accounts or all balances are 0

**Use Case:**
```python
total = get_total_balance(user_id)  # Example: 6500.00
# Display on dashboard as "Total Balance: ₹6,500"
```

---

## Transaction Management Functions

### 13. `add_transaction(user_id, account_id, category_id, amount, transaction_date, description='')`

**Purpose:** Record a new income or expense transaction

**Process:**
1. Insert transaction into `transactions` table
2. Get transaction ID
3. Look up category type (income or expense)
4. Update account balance:
   - **Income**: Add amount to balance
   - **Expense**: Subtract amount from balance
5. Commit both operations (transaction + balance update)

**SQL Queries:**
```sql
-- 1. Insert transaction
INSERT INTO transactions (user_id, account_id, category_id, amount, transaction_date, description) 
VALUES (%s, %s, %s, %s, %s, %s)

-- 2. Get category type
SELECT type FROM categories WHERE id = %s

-- 3a. If income:
UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s

-- 3b. If expense:
UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s
```

**Why it's important:**
- **Atomicity**: Both transaction record and balance update succeed or fail together
- **Data Integrity**: Account balance always reflects transaction history

**Example:**
```python
# User spends ₹250 on food from Cash account
add_transaction(
    user_id=1,
    account_id=1,  # Cash account
    category_id=1,  # Food category
    amount=250.00,
    transaction_date='2025-10-25',
    description='Lunch at campus cafeteria'
)
# Cash balance automatically reduced by ₹250
```

---

### 14. `get_recent_transactions(user_id, limit=5)`

**Purpose:** Fetch the most recent transactions for dashboard display

**SQL Query:**
```sql
SELECT t.*, c.name as category_name, c.type as category_type, 
       c.color_code, a.account_name
FROM transactions t
JOIN categories c ON t.category_id = c.id
JOIN accounts a ON t.account_id = a.id
WHERE t.user_id = %s
ORDER BY t.transaction_date DESC, t.created_at DESC
LIMIT %s
```

**What the JOIN does:**
- Combines data from 3 tables: transactions, categories, accounts
- Returns enriched data with names instead of just IDs
- Example result:
  ```python
  {
    'id': 45,
    'amount': 250.00,
    'transaction_date': '2025-10-25',
    'description': 'Lunch',
    'category_name': 'Food',  # From categories table
    'category_type': 'expense',
    'color_code': '#ff6384',
    'account_name': 'Cash'  # From accounts table
  }
  ```

---

### 15. `get_all_transactions(user_id, limit=100, offset=0)`

**Purpose:** Get all transactions with pagination support

**Parameters:**
- `user_id` (int): User's ID
- `limit` (int): How many transactions per page (default 100)
- `offset` (int): Skip this many transactions (for pagination)

**Pagination Example:**
```python
# Page 1 (first 100 transactions)
page1 = get_all_transactions(user_id, limit=100, offset=0)

# Page 2 (transactions 101-200)
page2 = get_all_transactions(user_id, limit=100, offset=100)

# Page 3 (transactions 201-300)
page3 = get_all_transactions(user_id, limit=100, offset=200)
```

**Why pagination:**
- **Performance**: Don't load 1000s of transactions at once
- **Memory**: Reduces server memory usage
- **UX**: Faster page loads

---

### 16. `get_transaction_by_id(transaction_id, user_id)`

**Purpose:** Retrieve a specific transaction (used for editing)

**SQL Query:**
```sql
SELECT t.*, c.name as category_name, c.type as category_type, a.account_name
FROM transactions t
JOIN categories c ON t.category_id = c.id
JOIN accounts a ON t.account_id = a.id
WHERE t.id = %s AND t.user_id = %s
```

**Security Note:** 
- The `AND t.user_id = %s` ensures users can only access their own transactions
- Prevents unauthorized access to other users' data

---

### 17. `update_transaction(transaction_id, user_id, account_id, category_id, amount, transaction_date, description)`

**Purpose:** Edit an existing transaction (most complex function!)

**Process (5 steps):**

1. **Fetch old transaction:**
   ```sql
   SELECT * FROM transactions WHERE id = %s AND user_id = %s
   ```

2. **Get old and new category types:**
   ```sql
   SELECT type FROM categories WHERE id = %s
   ```

3. **Reverse old transaction's effect on balance:**
   ```sql
   -- If old was income, subtract it back
   UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s
   
   -- If old was expense, add it back
   UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s
   ```

4. **Update transaction record:**
   ```sql
   UPDATE transactions 
   SET account_id = %s, category_id = %s, amount = %s, 
       transaction_date = %s, description = %s
   WHERE id = %s AND user_id = %s
   ```

5. **Apply new transaction's effect on balance:**
   ```sql
   -- If new is income, add it
   UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s
   
   -- If new is expense, subtract it
   UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s
   ```

**Why so complex:**
- Must maintain data integrity: account balance must always reflect current transactions
- Must handle category changes (expense→income or vice versa)
- Must handle amount changes
- Must handle account changes (moving transaction to different account)

**Example Scenario:**
```
Original: ₹100 expense from Cash
Changed to: ₹150 income to Bank

Steps:
1. Add ₹100 back to Cash (reverse old expense)
2. Update transaction record
3. Add ₹150 to Bank (apply new income)
```

---

### 18. `delete_transaction(transaction_id, user_id)`

**Purpose:** Remove a transaction and adjust account balance

**Process:**
1. Fetch transaction with category type
2. Reverse its effect on account balance
3. Delete the transaction record

**SQL Queries:**
```sql
-- 1. Get transaction
SELECT t.*, c.type as category_type 
FROM transactions t
JOIN categories c ON t.category_id = c.id
WHERE t.id = %s AND t.user_id = %s

-- 2. Reverse effect
UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s  -- if income
UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s  -- if expense

-- 3. Delete
DELETE FROM transactions WHERE id = %s AND user_id = %s
```

---

### 19. `filter_transactions(user_id, start_date=None, end_date=None, category_id=None)`

**Purpose:** Search/filter transactions by date range and category

**Parameters:**
- All optional: pass `None` to skip that filter
- `start_date`: Earliest date to include
- `end_date`: Latest date to include
- `category_id`: Filter by specific category

**Dynamic SQL Query:**
```sql
SELECT t.*, c.name as category_name, c.type as category_type, 
       c.color_code, a.account_name
FROM transactions t
JOIN categories c ON t.category_id = c.id
JOIN accounts a ON t.account_id = a.id
WHERE t.user_id = %s
  AND t.transaction_date >= %s  -- Only if start_date provided
  AND t.transaction_date <= %s  -- Only if end_date provided
  AND t.category_id = %s        -- Only if category_id provided
ORDER BY t.transaction_date DESC
```

**Use Cases:**
```python
# All October 2025 transactions
filter_transactions(user_id, '2025-10-01', '2025-10-31')

# All Food transactions
filter_transactions(user_id, category_id=1)

# Food transactions in October
filter_transactions(user_id, '2025-10-01', '2025-10-31', category_id=1)
```

---

### 20. `get_monthly_spending(user_id, month_year)`

**Purpose:** Calculate total expenses for a specific month

**Parameters:**
- `month_year` (string): Format "YYYY-MM" (e.g., "2025-10")

**SQL Query:**
```sql
SELECT SUM(t.amount) as total
FROM transactions t
JOIN categories c ON t.category_id = c.id
WHERE t.user_id = %s 
  AND DATE_FORMAT(t.transaction_date, '%Y-%m') = %s
  AND c.type = 'expense'
```

**Returns:** Float (total spending for the month)

**Use Case:**
```python
oct_spending = get_monthly_spending(user_id, '2025-10')  # Returns: 4500.00
# Display: "You spent ₹4,500 in October"
```

---

### 21. `get_category_spending(user_id, month_year)`

**Purpose:** Break down spending by category for a specific month

**SQL Query:**
```sql
SELECT c.id, c.name, c.color_code, SUM(t.amount) as total
FROM transactions t
JOIN categories c ON t.category_id = c.id
WHERE t.user_id = %s 
  AND DATE_FORMAT(t.transaction_date, '%Y-%m') = %s
  AND c.type = 'expense'
GROUP BY c.id, c.name, c.color_code
ORDER BY total DESC
```

**Returns:** List of categories with spending amounts
```python
[
  {'id': 1, 'name': 'Food', 'color_code': '#ff6384', 'total': 2000.00},
  {'id': 2, 'name': 'Transport', 'color_code': '#36a2eb', 'total': 1500.00},
  {'id': 4, 'name': 'Entertainment', 'color_code': '#4bc0c0', 'total': 800.00}
]
```

**Use Case:**
- Powers the pie chart on dashboard
- Shows which categories consume most budget

---

### 22. `get_monthly_trend(user_id, months=6)`

**Purpose:** Get income vs expense data for last N months (trend analysis)

**SQL Query:**
```sql
SELECT DATE_FORMAT(t.transaction_date, '%Y-%m') as month,
       SUM(CASE WHEN c.type = 'expense' THEN t.amount ELSE 0 END) as expenses,
       SUM(CASE WHEN c.type = 'income' THEN t.amount ELSE 0 END) as income
FROM transactions t
JOIN categories c ON t.category_id = c.id
WHERE t.user_id = %s
  AND t.transaction_date >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
GROUP BY month
ORDER BY month
```

**What `CASE WHEN` does:**
- Conditional aggregation: separates income and expense in same query
- `SUM(CASE WHEN c.type = 'expense' THEN t.amount ELSE 0 END)` = sum only expenses
- `SUM(CASE WHEN c.type = 'income' THEN t.amount ELSE 0 END)` = sum only income

**Returns:**
```python
[
  {'month': '2025-05', 'expenses': 3500.00, 'income': 5000.00},
  {'month': '2025-06', 'expenses': 4200.00, 'income': 5000.00},
  {'month': '2025-07', 'expenses': 3800.00, 'income': 6000.00}
]
```

**Use Case:**
- Powers the monthly trend line chart
- Shows spending patterns over time

---

## Budget Management Functions

### 23. `set_budget(user_id, category_id, month_year, budget_limit)`

**Purpose:** Set or update budget limit for a category in a specific month

**Parameters:**
- `month_year` (string): "YYYY-MM" format
- `budget_limit` (float): Maximum allowed spending

**SQL Query:**
```sql
INSERT INTO budgets (user_id, category_id, month_year, budget_limit)
VALUES (%s, %s, %s, %s)
ON DUPLICATE KEY UPDATE budget_limit = %s
```

**What `ON DUPLICATE KEY UPDATE` does:**
- If budget already exists for this user+category+month, update it
- If doesn't exist, create new budget
- Prevents duplicate budgets for same category/month

**Example:**
```python
# Set Food budget for October 2025
set_budget(user_id, category_id=1, month_year='2025-10', budget_limit=3000.00)
```

---

### 24. `get_budgets(user_id, month_year)`

**Purpose:** Get all budgets for a month with actual spending

**SQL Query:**
```sql
SELECT b.*, c.name as category_name, c.color_code,
       COALESCE(
           (SELECT SUM(t.amount)
            FROM transactions t
            WHERE t.user_id = %s
              AND t.category_id = b.category_id
              AND DATE_FORMAT(t.transaction_date, '%Y-%m') = %s),
           0
       ) as spent
FROM budgets b
JOIN categories c ON b.category_id = c.id
WHERE b.user_id = %s AND b.month_year = %s
ORDER BY c.name
```

**What `COALESCE` does:**
- If subquery returns NULL (no transactions), use 0 instead
- Prevents NULL values in spent column

**Returns:**
```python
[
  {
    'id': 1,
    'category_name': 'Food',
    'budget_limit': 3000.00,
    'spent': 2750.00,  # From subquery
    'color_code': '#ff6384'
  },
  {
    'id': 2,
    'category_name': 'Transport',
    'budget_limit': 1500.00,
    'spent': 1800.00,  # Over budget!
    'color_code': '#36a2eb'
  }
]
```

**Use Case:**
- Display budget progress bars
- Calculate percentage: (spent / budget_limit) * 100
- Show alerts when spent > 90% or > 100%

---

### 25. `get_budget_status(user_id, month_year)`

**Purpose:** Get overall budget summary for a month

**SQL Query:**
```sql
SELECT 
    SUM(b.budget_limit) as total_budget,
    SUM(COALESCE(
        (SELECT SUM(t.amount)
         FROM transactions t
         WHERE t.user_id = %s
           AND t.category_id = b.category_id
           AND DATE_FORMAT(t.transaction_date, '%Y-%m') = %s),
        0
    )) as total_spent
FROM budgets b
WHERE b.user_id = %s AND b.month_year = %s
```

**Returns:**
```python
{
    'total_budget': 10000.00,    # Sum of all budget limits
    'total_spent': 8500.00,      # Sum of all actual spending
    'remaining': 1500.00         # Calculated: budget - spent
}
```

**Use Case:**
```python
status = get_budget_status(user_id, '2025-10')
print(f"Budget: ₹{status['total_budget']}")
print(f"Spent: ₹{status['total_spent']}")
print(f"Remaining: ₹{status['remaining']}")
```

---

### 26. `delete_budget(budget_id, user_id)`

**Purpose:** Remove a budget

**SQL Query:**
```sql
DELETE FROM budgets WHERE id = %s AND user_id = %s
```

**Security:** The `user_id` check prevents users from deleting other users' budgets

---

## Security & Best Practices

### 1. **Parameterized Queries**
```python
# ✅ SECURE - Parameterized
cursor.execute("SELECT * FROM users WHERE email = %s", (email,))

# ❌ INSECURE - String concatenation
cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")  # SQL Injection risk!
```

**Why it matters:**
- Prevents SQL injection attacks
- Database properly escapes special characters

---

### 2. **User Data Isolation**
Every query includes `WHERE user_id = %s`:
```sql
SELECT * FROM transactions WHERE user_id = %s
```

**Why it matters:**
- Users can only see their own data
- Privacy protection
- Multi-tenant security

---

### 3. **Transaction Rollback**
```python
try:
    cursor.execute(sql)
    conn.commit()  # Save changes
except:
    conn.rollback()  # Undo changes on error
```

**Why it matters:**
- Maintains data consistency
- Prevents partial updates (e.g., transaction added but balance not updated)

---

### 4. **Connection Management**
```python
try:
    with conn.cursor() as cursor:
        # Do database operations
finally:
    conn.close()  # Always close connection
```

**Why it matters:**
- Prevents connection leaks
- Frees database resources
- Improves application performance

---

### 5. **Error Handling**
```python
if not conn:
    return None  # Graceful failure

try:
    # Database operation
except pymysql.Error as e:
    print(f"Error: {e}")  # Log error
    return None  # Return safe default
```

**Why it matters:**
- Application doesn't crash on database errors
- Errors are logged for debugging
- User sees friendly error message instead of stack trace

---

## Function Summary Table

| # | Function | Purpose | Tables Used | Returns |
|---|----------|---------|-------------|---------|
| 1 | `get_user_by_email()` | Login authentication | users | User dict |
| 2 | `get_user_by_id()` | Session validation | users | User dict |
| 3 | `create_user()` | Registration | users, categories, accounts | User ID |
| 4 | `update_user_password()` | Change password | users | Boolean |
| 5 | `create_default_categories()` | Setup new user | categories | Boolean |
| 6 | `get_user_categories()` | List categories | categories | Category list |
| 7 | `add_category()` | Create custom category | categories | Category ID |
| 8 | `create_default_account()` | Setup new user | accounts | Account ID |
| 9 | `get_user_accounts()` | List accounts | accounts | Account list |
| 10 | `add_account()` | Create account | accounts | Account ID |
| 11 | `update_account_balance()` | Adjust balance | accounts | Boolean |
| 12 | `get_total_balance()` | Dashboard summary | accounts | Float |
| 13 | `add_transaction()` | Record income/expense | transactions, categories, accounts | Transaction ID |
| 14 | `get_recent_transactions()` | Dashboard display | transactions, categories, accounts | Transaction list |
| 15 | `get_all_transactions()` | Transaction page | transactions, categories, accounts | Transaction list |
| 16 | `get_transaction_by_id()` | Edit transaction | transactions, categories, accounts | Transaction dict |
| 17 | `update_transaction()` | Modify transaction | transactions, categories, accounts | Boolean |
| 18 | `delete_transaction()` | Remove transaction | transactions, categories, accounts | Boolean |
| 19 | `filter_transactions()` | Search/filter | transactions, categories, accounts | Transaction list |
| 20 | `get_monthly_spending()` | Monthly total | transactions, categories | Float |
| 21 | `get_category_spending()` | Category breakdown | transactions, categories | Category spending list |
| 22 | `get_monthly_trend()` | Trend analysis | transactions, categories | Monthly data list |
| 23 | `set_budget()` | Create/update budget | budgets | Budget ID |
| 24 | `get_budgets()` | Budget tracking | budgets, categories, transactions | Budget list |
| 25 | `get_budget_status()` | Budget summary | budgets, transactions | Status dict |
| 26 | `delete_budget()` | Remove budget | budgets | Boolean |

---

## Key Takeaways for Professor

1. **Separation of Concerns**: Database logic is separate from application logic (`app.py` doesn't contain SQL)

2. **Reusability**: Functions can be called from multiple routes (e.g., `get_user_categories()` used in dashboard, transactions, budgets)

3. **Data Integrity**: Transaction-based operations ensure account balances always match transaction history

4. **Security**: Parameterized queries, user data isolation, password hashing

5. **Scalability**: Pagination support, efficient queries with JOINs instead of multiple queries

6. **User Experience**: Default categories and accounts created automatically on registration

7. **Flexibility**: Dynamic SQL for filtering, optional parameters for different use cases

8. **Error Handling**: Graceful failures with rollback and safe default returns

---

## Example Data Flow

**User adds expense:**
```
1. User clicks "Add Transaction" → Fill form → Submit
2. app.py receives form data
3. app.py calls: add_transaction(user_id, account_id, category_id, amount, date, description)
4. database.py:
   a. INSERT transaction into database
   b. SELECT category type
   c. UPDATE account balance (subtract if expense)
   d. COMMIT both operations
5. Return transaction_id to app.py
6. app.py shows success message
7. User sees updated balance and transaction list
```

---

## Testing This Code

```python
# Test user creation
user_id = create_user('Test Student', 'test@college.edu', 'hashed_password')
print(f"Created user ID: {user_id}")

# Test transaction
accounts = get_user_accounts(user_id)
categories = get_user_categories(user_id, 'expense')
transaction_id = add_transaction(
    user_id, 
    accounts[0]['id'],  # Cash account
    categories[0]['id'],  # Food category
    250.00, 
    '2025-10-25', 
    'Lunch'
)
print(f"Transaction added: {transaction_id}")

# Check balance
balance = get_total_balance(user_id)
print(f"Current balance: ₹{balance}")  # Should be -250.00
```

---

**End of Documentation**

*This database layer provides a robust, secure, and maintainable foundation for the Student Expense Tracker application.*

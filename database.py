"""
Database connection and helper functions for Student Expense Tracker
"""
import pymysql
from datetime import datetime
from decimal import Decimal

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '2107062',
    'database': 'expense_tracker',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    """
    Create and return a database connection
    """
    try:
        connection = pymysql.connect(**DB_CONFIG)
        return connection
    except pymysql.Error as e:
        print(f"Database connection error: {e}")
        return None

# ============= USER FUNCTIONS =============

def get_user_by_email(email):
    """Get user by email address"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM users WHERE email = %s"
            cursor.execute(sql, (email,))
            result = cursor.fetchone()
            return result
    finally:
        conn.close()

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM users WHERE id = %s"
            cursor.execute(sql, (user_id,))
            result = cursor.fetchone()
            return result
    finally:
        conn.close()

def create_user(username, email, password_hash):
    """Create a new user and return user_id"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)"
            cursor.execute(sql, (username, email, password_hash))
            conn.commit()
            user_id = cursor.lastrowid
            
            # Create default categories for new user
            create_default_categories(user_id)
            
            # Create default account
            create_default_account(user_id)
            
            return user_id
    except pymysql.Error as e:
        print(f"Error creating user: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def update_user_password(user_id, new_password_hash):
    """Update user password"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cursor:
            sql = "UPDATE users SET password_hash = %s WHERE id = %s"
            cursor.execute(sql, (new_password_hash, user_id))
            conn.commit()
            return True
    except pymysql.Error as e:
        print(f"Error updating password: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

# ============= CATEGORY FUNCTIONS =============

def create_default_categories(user_id):
    """Create default categories for a new user"""
    conn = get_db_connection()
    if not conn:
        return False
    
    default_categories = [
        ('Food', 'expense', '#ff6384'),
        ('Transport', 'expense', '#36a2eb'),
        ('Study Materials', 'expense', '#ffce56'),
        ('Entertainment', 'expense', '#4bc0c0'),
        ('Others', 'expense', '#9966ff'),
        ('Allowance', 'income', '#4caf50'),
        ('Part-time Job', 'income', '#8bc34a'),
        ('Scholarship', 'income', '#cddc39')
    ]
    
    try:
        with conn.cursor() as cursor:
            sql = "INSERT INTO categories (user_id, name, type, color_code) VALUES (%s, %s, %s, %s)"
            for name, cat_type, color in default_categories:
                cursor.execute(sql, (user_id, name, cat_type, color))
            conn.commit()
            return True
    except pymysql.Error as e:
        print(f"Error creating default categories: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_user_categories(user_id, cat_type=None):
    """Get all categories for a user, optionally filtered by type"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            if cat_type:
                sql = "SELECT * FROM categories WHERE user_id = %s AND type = %s ORDER BY name"
                cursor.execute(sql, (user_id, cat_type))
            else:
                sql = "SELECT * FROM categories WHERE user_id = %s ORDER BY type, name"
                cursor.execute(sql, (user_id,))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def add_category(user_id, name, cat_type, color_code='#6c757d'):
    """Add a new category"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = "INSERT INTO categories (user_id, name, type, color_code) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (user_id, name, cat_type, color_code))
            conn.commit()
            return cursor.lastrowid
    except pymysql.Error as e:
        print(f"Error adding category: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

# ============= ACCOUNT FUNCTIONS =============

def create_default_account(user_id):
    """Create default account for new user"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = "INSERT INTO accounts (user_id, account_name, account_type, current_balance) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (user_id, 'Cash', 'Cash', 0.00))
            conn.commit()
            return cursor.lastrowid
    except pymysql.Error as e:
        print(f"Error creating default account: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def get_user_accounts(user_id):
    """Get all accounts for a user"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM accounts WHERE user_id = %s ORDER BY account_name"
            cursor.execute(sql, (user_id,))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def add_account(user_id, account_name, account_type, initial_balance=0.00):
    """Add a new account"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = "INSERT INTO accounts (user_id, account_name, account_type, current_balance) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (user_id, account_name, account_type, initial_balance))
            conn.commit()
            return cursor.lastrowid
    except pymysql.Error as e:
        print(f"Error adding account: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def update_account_balance(account_id, amount, operation='add'):
    """Update account balance (add or subtract)"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cursor:
            if operation == 'add':
                sql = "UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s"
            else:
                sql = "UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s"
            cursor.execute(sql, (amount, account_id))
            conn.commit()
            return True
    except pymysql.Error as e:
        print(f"Error updating account balance: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_total_balance(user_id):
    """Get total balance across all accounts"""
    conn = get_db_connection()
    if not conn:
        return 0
    
    try:
        with conn.cursor() as cursor:
            sql = "SELECT SUM(current_balance) as total FROM accounts WHERE user_id = %s"
            cursor.execute(sql, (user_id,))
            result = cursor.fetchone()
            return float(result['total']) if result['total'] else 0.00
    finally:
        conn.close()

# ============= TRANSACTION FUNCTIONS =============

def add_transaction(user_id, account_id, category_id, amount, transaction_date, description=''):
    """Add a new transaction and update account balance"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            # Insert transaction
            sql = """INSERT INTO transactions (user_id, account_id, category_id, amount, transaction_date, description) 
                     VALUES (%s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql, (user_id, account_id, category_id, amount, transaction_date, description))
            transaction_id = cursor.lastrowid
            
            # Get category type to determine if we add or subtract from balance
            sql = "SELECT type FROM categories WHERE id = %s"
            cursor.execute(sql, (category_id,))
            category = cursor.fetchone()
            
            # Update account balance
            if category and category['type'] == 'income':
                sql = "UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s"
            else:
                sql = "UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s"
            cursor.execute(sql, (amount, account_id))
            
            conn.commit()
            return transaction_id
    except pymysql.Error as e:
        print(f"Error adding transaction: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def get_recent_transactions(user_id, limit=5):
    """Get recent transactions for a user"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT t.*, c.name as category_name, c.type as category_type, 
                            c.color_code, a.account_name
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     JOIN accounts a ON t.account_id = a.id
                     WHERE t.user_id = %s
                     ORDER BY t.transaction_date DESC, t.created_at DESC
                     LIMIT %s"""
            cursor.execute(sql, (user_id, limit))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def get_all_transactions(user_id, limit=100, offset=0):
    """Get all transactions for a user with pagination"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT t.*, c.name as category_name, c.type as category_type, 
                            c.color_code, a.account_name
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     JOIN accounts a ON t.account_id = a.id
                     WHERE t.user_id = %s
                     ORDER BY t.transaction_date DESC, t.created_at DESC
                     LIMIT %s OFFSET %s"""
            cursor.execute(sql, (user_id, limit, offset))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def get_transaction_by_id(transaction_id, user_id):
    """Get a specific transaction"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT t.*, c.name as category_name, c.type as category_type, a.account_name
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     JOIN accounts a ON t.account_id = a.id
                     WHERE t.id = %s AND t.user_id = %s"""
            cursor.execute(sql, (transaction_id, user_id))
            result = cursor.fetchone()
            return result
    finally:
        conn.close()

def update_transaction(transaction_id, user_id, account_id, category_id, amount, transaction_date, description):
    """Update an existing transaction"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cursor:
            # Get old transaction details
            sql = "SELECT * FROM transactions WHERE id = %s AND user_id = %s"
            cursor.execute(sql, (transaction_id, user_id))
            old_trans = cursor.fetchone()
            
            if not old_trans:
                return False
            
            # Get old and new category types
            sql = "SELECT type FROM categories WHERE id = %s"
            cursor.execute(sql, (old_trans['category_id'],))
            old_cat = cursor.fetchone()
            cursor.execute(sql, (category_id,))
            new_cat = cursor.fetchone()
            
            # Reverse old transaction effect on balance
            if old_cat['type'] == 'income':
                sql = "UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s"
            else:
                sql = "UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s"
            cursor.execute(sql, (old_trans['amount'], old_trans['account_id']))
            
            # Update transaction
            sql = """UPDATE transactions 
                     SET account_id = %s, category_id = %s, amount = %s, 
                         transaction_date = %s, description = %s
                     WHERE id = %s AND user_id = %s"""
            cursor.execute(sql, (account_id, category_id, amount, transaction_date, description, transaction_id, user_id))
            
            # Apply new transaction effect on balance
            if new_cat['type'] == 'income':
                sql = "UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s"
            else:
                sql = "UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s"
            cursor.execute(sql, (amount, account_id))
            
            conn.commit()
            return True
    except pymysql.Error as e:
        print(f"Error updating transaction: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def delete_transaction(transaction_id, user_id):
    """Delete a transaction and adjust account balance"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cursor:
            # Get transaction details
            sql = """SELECT t.*, c.type as category_type 
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     WHERE t.id = %s AND t.user_id = %s"""
            cursor.execute(sql, (transaction_id, user_id))
            trans = cursor.fetchone()
            
            if not trans:
                return False
            
            # Reverse transaction effect on balance
            if trans['category_type'] == 'income':
                sql = "UPDATE accounts SET current_balance = current_balance - %s WHERE id = %s"
            else:
                sql = "UPDATE accounts SET current_balance = current_balance + %s WHERE id = %s"
            cursor.execute(sql, (trans['amount'], trans['account_id']))
            
            # Delete transaction
            sql = "DELETE FROM transactions WHERE id = %s AND user_id = %s"
            cursor.execute(sql, (transaction_id, user_id))
            
            conn.commit()
            return True
    except pymysql.Error as e:
        print(f"Error deleting transaction: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def filter_transactions(user_id, start_date=None, end_date=None, category_id=None, sort_by='date_desc'):
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT t.*, c.name as category_name, c.type as category_type, 
                            c.color_code, a.account_name
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     JOIN accounts a ON t.account_id = a.id
                     WHERE t.user_id = %s"""
            params = [user_id]
            
            if start_date:
                sql += " AND t.transaction_date >= %s"
                params.append(start_date)
            if end_date:
                sql += " AND t.transaction_date <= %s"
                params.append(end_date)
            if category_id:
                sql += " AND t.category_id = %s"
                params.append(category_id)
            
            if sort_by == 'date_asc':
                sql += " ORDER BY t.transaction_date ASC, t.created_at ASC"
            elif sort_by == 'amount_desc':
                sql += " ORDER BY t.amount DESC, t.transaction_date DESC"
            elif sort_by == 'amount_asc':
                sql += " ORDER BY t.amount ASC, t.transaction_date DESC"
            else:
                sql += " ORDER BY t.transaction_date DESC, t.created_at DESC"
            
            cursor.execute(sql, params)
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def get_monthly_spending(user_id, month_year):
    """Get total spending for a specific month (format: YYYY-MM)"""
    conn = get_db_connection()
    if not conn:
        return 0
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT SUM(t.amount) as total
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     WHERE t.user_id = %s 
                     AND DATE_FORMAT(t.transaction_date, '%%Y-%%m') = %s
                     AND c.type = 'expense'"""
            cursor.execute(sql, (user_id, month_year))
            result = cursor.fetchone()
            return float(result['total']) if result['total'] else 0.00
    finally:
        conn.close()

def get_category_spending(user_id, month_year):
    """Get spending breakdown by category for a month"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT c.id, c.name, c.color_code, SUM(t.amount) as total
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     WHERE t.user_id = %s 
                     AND DATE_FORMAT(t.transaction_date, '%%Y-%%m') = %s
                     AND c.type = 'expense'
                     GROUP BY c.id, c.name, c.color_code
                     ORDER BY total DESC"""
            cursor.execute(sql, (user_id, month_year))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def get_monthly_trend(user_id, months=6):
    """Get spending trend for last N months"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT DATE_FORMAT(t.transaction_date, '%%Y-%%m') as month,
                            SUM(CASE WHEN c.type = 'expense' THEN t.amount ELSE 0 END) as expenses,
                            SUM(CASE WHEN c.type = 'income' THEN t.amount ELSE 0 END) as income
                     FROM transactions t
                     JOIN categories c ON t.category_id = c.id
                     WHERE t.user_id = %s
                     AND t.transaction_date >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
                     GROUP BY month
                     ORDER BY month"""
            cursor.execute(sql, (user_id, months))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

# ============= BUDGET FUNCTIONS =============

def set_budget(user_id, category_id, month_year, budget_limit):
    """Set or update budget for a category in a specific month"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = """INSERT INTO budgets (user_id, category_id, month_year, budget_limit)
                     VALUES (%s, %s, %s, %s)
                     ON DUPLICATE KEY UPDATE budget_limit = %s"""
            cursor.execute(sql, (user_id, category_id, month_year, budget_limit, budget_limit))
            conn.commit()
            return cursor.lastrowid
    except pymysql.Error as e:
        print(f"Error setting budget: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def get_budgets(user_id, month_year):
    """Get all budgets for a user in a specific month"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT b.*, c.name as category_name, c.color_code,
                            COALESCE(
                                (SELECT SUM(t.amount)
                                 FROM transactions t
                                 WHERE t.user_id = %s
                                 AND t.category_id = b.category_id
                                 AND DATE_FORMAT(t.transaction_date, '%%Y-%%m') = %s),
                                0
                            ) as spent
                     FROM budgets b
                     JOIN categories c ON b.category_id = c.id
                     WHERE b.user_id = %s AND b.month_year = %s
                     ORDER BY c.name"""
            cursor.execute(sql, (user_id, month_year, user_id, month_year))
            result = cursor.fetchall()
            return result
    finally:
        conn.close()

def get_budget_status(user_id, month_year):
    """Get budget status summary for a month"""
    conn = get_db_connection()
    if not conn:
        return {'total_budget': 0, 'total_spent': 0, 'remaining': 0}
    
    try:
        with conn.cursor() as cursor:
            sql = """SELECT 
                        SUM(b.budget_limit) as total_budget,
                        SUM(COALESCE(
                            (SELECT SUM(t.amount)
                             FROM transactions t
                             WHERE t.user_id = %s
                             AND t.category_id = b.category_id
                             AND DATE_FORMAT(t.transaction_date, '%%Y-%%m') = %s),
                            0
                        )) as total_spent
                     FROM budgets b
                     WHERE b.user_id = %s AND b.month_year = %s"""
            cursor.execute(sql, (user_id, month_year, user_id, month_year))
            result = cursor.fetchone()
            
            if result and result['total_budget']:
                total_budget = float(result['total_budget'])
                total_spent = float(result['total_spent']) if result['total_spent'] else 0
                return {
                    'total_budget': total_budget,
                    'total_spent': total_spent,
                    'remaining': total_budget - total_spent
                }
            return {'total_budget': 0, 'total_spent': 0, 'remaining': 0}
    finally:
        conn.close()

def delete_budget(budget_id, user_id):
    """Delete a budget"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cursor:
            sql = "DELETE FROM budgets WHERE id = %s AND user_id = %s"
            cursor.execute(sql, (budget_id, user_id))
            conn.commit()
            return True
    except pymysql.Error as e:
        print(f"Error deleting budget: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

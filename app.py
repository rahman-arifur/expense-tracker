from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import csv
from io import StringIO
import database as db

app = Flask(__name__)
app.secret_key = 'dev-secret-key-change-in-production-f8e3a9d2c1b4567890abcdef12345678'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# ============= AUTHENTICATION DECORATOR =============

def login_required(f):
    """Decorator to protect routes that require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============= AUTHENTICATION ROUTES =============

@app.route('/')
def index():
    """Home page - redirect to dashboard if logged in, otherwise to login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')
        
        # Check if user already exists
        existing_user = db.get_user_by_email(email)
        if existing_user:
            flash('Email already registered. Please login.', 'danger')
            return redirect(url_for('login'))
        
        # Create user
        password_hash = generate_password_hash(password)
        user_id = db.create_user(username, email, password_hash)
        
        if user_id:
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'danger')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('login.html')
        
        user = db.get_user_by_email(email)
        
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['email'] = user['email']
            
            if remember:
                session.permanent = True
            
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

# ============= DASHBOARD =============

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    user_id = session['user_id']
    current_month = datetime.now().strftime('%Y-%m')
    
    # Get summary data
    total_balance = db.get_total_balance(user_id)
    monthly_spending = db.get_monthly_spending(user_id, current_month)
    budget_status = db.get_budget_status(user_id, current_month)
    recent_transactions = db.get_recent_transactions(user_id, 5)
    
    # Get monthly trend data for chart
    monthly_trend = db.get_monthly_trend(user_id, 6)
    
    # Get category spending for pie chart
    category_spending = db.get_category_spending(user_id, current_month)
    
    return render_template('dashboard.html',
                         total_balance=total_balance,
                         monthly_spending=monthly_spending,
                         budget_status=budget_status,
                         recent_transactions=recent_transactions,
                         monthly_trend=monthly_trend,
                         category_spending=category_spending,
                         current_date=datetime.now())

# ============= TRANSACTION ROUTES =============

@app.route('/transactions')
@login_required
def transactions():
    """View all transactions"""
    user_id = session['user_id']
    
    # Get filter parameters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    category_id = request.args.get('category_id')
    sort_by = request.args.get('sort_by', 'date_desc')  # Default: newest first
    
    # Get transactions
    if start_date or end_date or category_id or sort_by != 'date_desc':
        all_transactions = db.filter_transactions(user_id, start_date, end_date, category_id, sort_by)
    else:
        all_transactions = db.get_all_transactions(user_id, limit=200)
    
    # Get categories for filter dropdown
    categories = db.get_user_categories(user_id)
    
    return render_template('transactions.html',
                         transactions=all_transactions,
                         categories=categories,
                         start_date=start_date,
                         end_date=end_date,
                         selected_category=category_id,
                         sort_by=sort_by)

@app.route('/add_transaction', methods=['GET', 'POST'])
@login_required
def add_transaction():
    """Add a new transaction"""
    user_id = session['user_id']
    
    if request.method == 'POST':
        try:
            account_id = int(request.form.get('account_id'))
            category_id = int(request.form.get('category_id'))
            amount = float(request.form.get('amount'))
            transaction_date = request.form.get('transaction_date')
            description = request.form.get('description', '').strip()
            
            # Validation
            if amount <= 0:
                flash('Amount must be greater than zero.', 'danger')
                return redirect(url_for('add_transaction'))
            
            if not transaction_date:
                transaction_date = datetime.now().strftime('%Y-%m-%d')
            
            # Add transaction
            transaction_id = db.add_transaction(user_id, account_id, category_id, 
                                               amount, transaction_date, description)
            
            if transaction_id:
                flash('Transaction added successfully!', 'success')
                return redirect(url_for('transactions'))
            else:
                flash('Failed to add transaction. Please try again.', 'danger')
        except (ValueError, TypeError) as e:
            flash('Invalid input. Please check your data.', 'danger')
    
    # Get accounts and categories
    accounts = db.get_user_accounts(user_id)
    categories = db.get_user_categories(user_id)
    
    return render_template('add_transaction.html',
                         accounts=accounts,
                         categories=categories,
                         today=datetime.now().strftime('%Y-%m-%d'))

@app.route('/edit_transaction/<int:transaction_id>', methods=['GET', 'POST'])
@login_required
def edit_transaction(transaction_id):
    """Edit an existing transaction"""
    user_id = session['user_id']
    
    if request.method == 'POST':
        try:
            account_id = int(request.form.get('account_id'))
            category_id = int(request.form.get('category_id'))
            amount = float(request.form.get('amount'))
            transaction_date = request.form.get('transaction_date')
            description = request.form.get('description', '').strip()
            
            # Validation
            if amount <= 0:
                flash('Amount must be greater than zero.', 'danger')
                return redirect(url_for('edit_transaction', transaction_id=transaction_id))
            
            # Update transaction
            success = db.update_transaction(transaction_id, user_id, account_id, category_id,
                                          amount, transaction_date, description)
            
            if success:
                flash('Transaction updated successfully!', 'success')
                return redirect(url_for('transactions'))
            else:
                flash('Failed to update transaction.', 'danger')
        except (ValueError, TypeError) as e:
            flash('Invalid input. Please check your data.', 'danger')
    
    # Get transaction details
    transaction = db.get_transaction_by_id(transaction_id, user_id)
    
    if not transaction:
        flash('Transaction not found.', 'danger')
        return redirect(url_for('transactions'))
    
    # Get accounts and categories
    accounts = db.get_user_accounts(user_id)
    categories = db.get_user_categories(user_id)
    
    return render_template('add_transaction.html',
                         transaction=transaction,
                         accounts=accounts,
                         categories=categories,
                         edit_mode=True)

@app.route('/delete_transaction/<int:transaction_id>', methods=['POST'])
@login_required
def delete_transaction(transaction_id):
    """Delete a transaction"""
    user_id = session['user_id']
    
    success = db.delete_transaction(transaction_id, user_id)
    
    if success:
        flash('Transaction deleted successfully!', 'success')
    else:
        flash('Failed to delete transaction.', 'danger')
    
    return redirect(url_for('transactions'))

# ============= BUDGET ROUTES =============

@app.route('/budgets', methods=['GET', 'POST'])
@login_required
def budgets():
    """Budget management"""
    user_id = session['user_id']
    
    # Get selected month or use current month
    month_year = request.args.get('month', datetime.now().strftime('%Y-%m'))
    
    if request.method == 'POST':
        try:
            category_id = int(request.form.get('category_id'))
            budget_limit = float(request.form.get('budget_limit'))
            month_year_post = request.form.get('month_year')
            
            if budget_limit <= 0:
                flash('Budget limit must be greater than zero.', 'danger')
            else:
                budget_id = db.set_budget(user_id, category_id, month_year_post, budget_limit)
                if budget_id:
                    flash('Budget set successfully!', 'success')
                    return redirect(url_for('budgets', month=month_year_post))
                else:
                    flash('Failed to set budget.', 'danger')
        except (ValueError, TypeError) as e:
            flash('Invalid input. Please check your data.', 'danger')
    
    # Get budgets for the selected month
    user_budgets = db.get_budgets(user_id, month_year)
    
    # Calculate percentages and alerts
    for budget in user_budgets:
        budget['percentage'] = (float(budget['spent']) / float(budget['budget_limit']) * 100) if budget['budget_limit'] > 0 else 0
        budget['is_warning'] = budget['percentage'] >= 90
        budget['is_danger'] = budget['percentage'] >= 100
    
    # Get expense categories
    categories = db.get_user_categories(user_id, 'expense')
    
    return render_template('budgets.html',
                         budgets=user_budgets,
                         categories=categories,
                         current_month=month_year)

@app.route('/delete_budget/<int:budget_id>', methods=['POST'])
@login_required
def delete_budget(budget_id):
    """Delete a budget"""
    user_id = session['user_id']
    
    success = db.delete_budget(budget_id, user_id)
    
    if success:
        flash('Budget deleted successfully!', 'success')
    else:
        flash('Failed to delete budget.', 'danger')
    
    return redirect(url_for('budgets'))

# ============= REPORTS ROUTES =============

@app.route('/reports')
@login_required
def reports():
    """Reports and analytics"""
    user_id = session['user_id']
    
    # Get selected month or use current month
    month_year = request.args.get('month', datetime.now().strftime('%Y-%m'))
    
    # Get monthly summary
    category_spending = db.get_category_spending(user_id, month_year)
    
    # Convert Decimal to float for all amounts
    for cat in category_spending:
        cat['total'] = float(cat['total'])
    
    total_spending = sum(cat['total'] for cat in category_spending)
    
    # Get monthly trend
    monthly_trend = db.get_monthly_trend(user_id, 12)
    
    # Get all transactions for the month
    start_date = f"{month_year}-01"
    # Get last day of month
    if month_year:
        year, month = map(int, month_year.split('-'))
        if month == 12:
            next_month = datetime(year + 1, 1, 1)
        else:
            next_month = datetime(year, month + 1, 1)
        last_day = (next_month - timedelta(days=1)).day
        end_date = f"{month_year}-{last_day:02d}"
    else:
        end_date = None
    
    monthly_transactions = db.filter_transactions(user_id, start_date, end_date)
    
    return render_template('reports.html',
                         category_spending=category_spending,
                         total_spending=total_spending,
                         monthly_trend=monthly_trend,
                         monthly_transactions=monthly_transactions,
                         current_month=month_year)

@app.route('/export_csv')
@login_required
def export_csv():
    """Export transactions to CSV"""
    user_id = session['user_id']
    
    # Get date range from query parameters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Get transactions
    if start_date or end_date:
        transactions = db.filter_transactions(user_id, start_date, end_date)
    else:
        transactions = db.get_all_transactions(user_id, limit=1000)
    
    # Create CSV
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Date', 'Category', 'Type', 'Account', 'Amount', 'Description'])
    
    # Write data
    for trans in transactions:
        writer.writerow([
            trans['transaction_date'],
            trans['category_name'],
            trans['category_type'],
            trans['account_name'],
            trans['amount'],
            trans['description'] or ''
        ])
    
    # Create response
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=transactions.csv'
    response.headers['Content-Type'] = 'text/csv'
    
    return response

# ============= ACCOUNT MANAGEMENT =============

@app.route('/add_account', methods=['POST'])
@login_required
def add_account():
    """Add a new account"""
    user_id = session['user_id']
    
    try:
        account_name = request.form.get('account_name', '').strip()
        account_type = request.form.get('account_type', '').strip()
        initial_balance = float(request.form.get('initial_balance', 0))
        
        if not account_name or not account_type:
            flash('Account name and type are required.', 'danger')
        else:
            account_id = db.add_account(user_id, account_name, account_type, initial_balance)
            if account_id:
                flash('Account added successfully!', 'success')
            else:
                flash('Failed to add account.', 'danger')
    except (ValueError, TypeError) as e:
        flash('Invalid input. Please check your data.', 'danger')
    
    return redirect(url_for('dashboard'))

@app.route('/add_category', methods=['POST'])
@login_required
def add_category():
    """Add a new category"""
    user_id = session['user_id']
    
    try:
        name = request.form.get('name', '').strip()
        cat_type = request.form.get('type', 'expense')
        color_code = request.form.get('color_code', '#6c757d')
        
        if not name:
            flash('Category name is required.', 'danger')
        else:
            category_id = db.add_category(user_id, name, cat_type, color_code)
            if category_id:
                flash('Category added successfully!', 'success')
            else:
                flash('Failed to add category.', 'danger')
    except Exception as e:
        flash('Invalid input. Please check your data.', 'danger')
    
    return redirect(request.referrer or url_for('dashboard'))

# ============= USER PROFILE/SETTINGS =============

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile and settings"""
    user_id = session['user_id']
    user = db.get_user_by_id(user_id)
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'change_password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            # Validation
            if not current_password or not new_password or not confirm_password:
                flash('All password fields are required.', 'danger')
                return render_template('profile.html', user=user)
            
            # Verify current password
            if not check_password_hash(user['password_hash'], current_password):
                flash('Current password is incorrect.', 'danger')
                return render_template('profile.html', user=user)
            
            # Check new password length
            if len(new_password) < 6:
                flash('New password must be at least 6 characters long.', 'danger')
                return render_template('profile.html', user=user)
            
            # Check passwords match
            if new_password != confirm_password:
                flash('New passwords do not match.', 'danger')
                return render_template('profile.html', user=user)
            
            # Update password
            new_password_hash = generate_password_hash(new_password)
            success = db.update_user_password(user_id, new_password_hash)
            
            if success:
                flash('Password changed successfully!', 'success')
            else:
                flash('Failed to change password. Please try again.', 'danger')
    
    return render_template('profile.html', user=user)

# ============= API ENDPOINTS FOR CHARTS =============

@app.route('/api/monthly_trend')
@login_required
def api_monthly_trend():
    """API endpoint for monthly trend data"""
    user_id = session['user_id']
    months = request.args.get('months', 6, type=int)
    
    data = db.get_monthly_trend(user_id, months)
    return jsonify(data)

@app.route('/api/category_spending')
@login_required
def api_category_spending():
    """API endpoint for category spending data"""
    user_id = session['user_id']
    month_year = request.args.get('month', datetime.now().strftime('%Y-%m'))
    
    data = db.get_category_spending(user_id, month_year)
    return jsonify(data)

# ============= ERROR HANDLERS =============

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    flash('Page not found.', 'warning')
    return redirect(url_for('dashboard') if 'user_id' in session else url_for('login'))

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    flash('An internal error occurred. Please try again.', 'danger')
    return redirect(url_for('dashboard') if 'user_id' in session else url_for('login'))

# ============= MAIN =============

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

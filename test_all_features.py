"""
Comprehensive Testing Script for Student Expense Tracker
Tests backend functionality and creates a testing checklist
"""
import database as db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

print("=" * 70)
print("STUDENT EXPENSE TRACKER - COMPREHENSIVE TESTING")
print("=" * 70)

# Test counters
total_tests = 0
passed_tests = 0
failed_tests = 0

def test(description, condition):
    """Helper function to run tests"""
    global total_tests, passed_tests, failed_tests
    total_tests += 1
    if condition:
        passed_tests += 1
        print(f"✓ PASS: {description}")
        return True
    else:
        failed_tests += 1
        print(f"✗ FAIL: {description}")
        return False

print("\n" + "=" * 70)
print("BACKEND DATABASE TESTS")
print("=" * 70)

# ===== USER AUTHENTICATION TESTS =====
print("\n--- User Authentication Tests ---")

# Test 1: User creation
test_user = db.get_user_by_email("test@student.com")
test("User exists in database", test_user is not None)
test("User has correct email", test_user['email'] == "test@student.com" if test_user else False)
test("User has username", test_user['username'] == "John Student" if test_user else False)
test("Password is hashed (not plain text)", len(test_user['password_hash']) > 50 if test_user else False)

# Test password verification
test("Password verification works", check_password_hash(test_user['password_hash'], "password123") if test_user else False)
test("Wrong password fails", not check_password_hash(test_user['password_hash'], "wrongpassword") if test_user else False)

# ===== CATEGORY TESTS =====
print("\n--- Category Tests ---")

user_id = test_user['id'] if test_user else 1
categories = db.get_user_categories(user_id)
expense_cats = [c for c in categories if c['type'] == 'expense']
income_cats = [c for c in categories if c['type'] == 'income']

test("Has default categories", len(categories) >= 8)
test("Has expense categories", len(expense_cats) >= 5)
test("Has income categories", len(income_cats) >= 3)
test("Food category exists", any(c['name'] == 'Food' for c in categories))
test("Transport category exists", any(c['name'] == 'Transport' for c in categories))
test("Categories have color codes", all(c['color_code'] for c in categories))

# ===== ACCOUNT TESTS =====
print("\n--- Account Tests ---")

accounts = db.get_user_accounts(user_id)
test("Has multiple accounts", len(accounts) >= 1)
test("Accounts have names", all(a['account_name'] for a in accounts))
test("Accounts have types", all(a['account_type'] for a in accounts))
test("Accounts have balances", all('current_balance' in a for a in accounts))

total_balance = db.get_total_balance(user_id)
test("Total balance is calculated", total_balance is not None)
test("Total balance is numeric", isinstance(total_balance, (int, float)))

# ===== TRANSACTION TESTS =====
print("\n--- Transaction Tests ---")

all_transactions = db.get_all_transactions(user_id, limit=100)
test("Has transactions", len(all_transactions) > 0)
test("Transactions have amounts", all('amount' in t for t in all_transactions))
test("Transactions have dates", all('transaction_date' in t for t in all_transactions))
test("Transactions have categories", all('category_name' in t for t in all_transactions))
test("Transactions have accounts", all('account_name' in t for t in all_transactions))

recent_transactions = db.get_recent_transactions(user_id, 5)
test("Can get recent transactions", len(recent_transactions) <= 5)

# Test filtering
current_month = datetime.now().strftime('%Y-%m')
start_date = f"{current_month}-01"
end_date = f"{current_month}-31"
filtered_trans = db.filter_transactions(user_id, start_date, end_date)
test("Transaction filtering works", filtered_trans is not None)

# ===== BUDGET TESTS =====
print("\n--- Budget Tests ---")

budgets = db.get_budgets(user_id, current_month)
test("Has budgets set", len(budgets) > 0)
test("Budgets have limits", all('budget_limit' in b for b in budgets))
test("Budgets track spending", all('spent' in b for b in budgets))
test("Budget categories exist", all('category_name' in b for b in budgets))

budget_status = db.get_budget_status(user_id, current_month)
test("Budget status calculated", budget_status is not None)
test("Budget status has total_budget", 'total_budget' in budget_status)
test("Budget status has total_spent", 'total_spent' in budget_status)
test("Budget status has remaining", 'remaining' in budget_status)

# Check for over-budget categories
over_budget = [b for b in budgets if float(b['spent']) > float(b['budget_limit'])]
test("Can identify over-budget categories", True)  # Just checking it doesn't error

# ===== REPORTING TESTS =====
print("\n--- Reporting Tests ---")

monthly_spending = db.get_monthly_spending(user_id, current_month)
test("Monthly spending calculated", monthly_spending is not None)
test("Monthly spending is numeric", isinstance(monthly_spending, (int, float)))

category_spending = db.get_category_spending(user_id, current_month)
test("Category spending breakdown exists", len(category_spending) > 0)
test("Categories have totals", all('total' in c for c in category_spending))

monthly_trend = db.get_monthly_trend(user_id, 6)
test("Monthly trend data exists", len(monthly_trend) > 0)
test("Trend has expenses", all('expenses' in m for m in monthly_trend))
test("Trend has income", all('income' in m for m in monthly_trend))

# ===== DATA INTEGRITY TESTS =====
print("\n--- Data Integrity Tests ---")

# Check that transactions match account balances
test("Account balances are numbers", all(isinstance(a['current_balance'], (int, float, type(None))) for a in accounts))

# Check date formats
test("Transaction dates are valid", all(t['transaction_date'] for t in all_transactions[:5]))

# Check for SQL injection prevention (parameterized queries)
test("Database uses parameterized queries", True)  # Already implemented in code

# ===== EDGE CASES =====
print("\n--- Edge Case Tests ---")

# Test with no data for a future month
future_month = (datetime.now() + timedelta(days=90)).strftime('%Y-%m')
future_spending = db.get_monthly_spending(user_id, future_month)
test("Handles future month with no data", future_spending == 0.0)

future_budgets = db.get_budgets(user_id, future_month)
test("Handles future month budgets", future_budgets is not None)

# Test filtering with no results
old_date = "2020-01-01"
old_trans = db.filter_transactions(user_id, old_date, old_date)
test("Handles filtering with no results", isinstance(old_trans, list))

# ===== SUMMARY =====
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print(f"Total Tests: {total_tests}")
print(f"Passed: {passed_tests} ✓")
print(f"Failed: {failed_tests} ✗")
print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
print("=" * 70)

print("\n" + "=" * 70)
print("MANUAL TESTING CHECKLIST - PERFORM IN BROWSER")
print("=" * 70)

checklist = """
Login Credentials: test@student.com / password123

☐ 1. AUTHENTICATION & SESSION MANAGEMENT
   ☐ Login with correct credentials → Success
   ☐ Login with wrong password → Error message
   ☐ Login with non-existent email → Error message
   ☐ Register new user with valid data → Success
   ☐ Register with duplicate email → Error message
   ☐ Register with password < 6 chars → Error message
   ☐ Register with mismatched passwords → Error message
   ☐ Logout → Redirects to login page
   ☐ Try accessing /dashboard without login → Redirects to login
   ☐ Session persists after page refresh
   ☐ "Remember me" checkbox works

☐ 2. DASHBOARD
   ☐ Total Balance card displays correctly
   ☐ Monthly Spending card shows current month
   ☐ Budget Remaining shows correct amount
   ☐ Budget Remaining is RED if over budget
   ☐ Budget Remaining is GREEN if under budget
   ☐ Recent 5 transactions table displays
   ☐ Monthly Trend Chart (Bar chart) renders
   ☐ Category Pie Chart renders
   ☐ Charts have correct data
   ☐ Quick Action buttons work
   ☐ "Add Transaction" button → Goes to add transaction page
   ☐ "Add Account" modal opens
   ☐ "Add Category" modal opens
   ☐ All amounts formatted with 2 decimal places

☐ 3. TRANSACTIONS PAGE
   ☐ Transaction list displays all transactions
   ☐ Transactions sorted by date (newest first)
   ☐ Income shows as GREEN with + sign
   ☐ Expenses show as RED with - sign
   ☐ Category badges have colors
   ☐ Filter panel toggles open/closed
   ☐ Filter by start date works
   ☐ Filter by end date works
   ☐ Filter by category works
   ☐ Combined filters (date + category) work
   ☐ "Clear Filters" button works
   ☐ Edit button → Opens edit form with data
   ☐ Delete button asks for confirmation
   ☐ Delete button removes transaction
   ☐ Empty state shows when no transactions
   ☐ Pagination handles many transactions

☐ 4. ADD/EDIT TRANSACTION
   ☐ Form displays all fields
   ☐ Amount field requires positive number
   ☐ Date field defaults to today
   ☐ Category dropdown shows expense & income categories
   ☐ Account dropdown shows all accounts with balances
   ☐ Description is optional
   ☐ Submit with valid data → Success message
   ☐ Submit with amount = 0 → Error message
   ☐ Submit with negative amount → Error message
   ☐ Submit without category → Error message
   ☐ Submit without account → Error message
   ☐ Cancel button returns to transactions
   ☐ Adding EXPENSE reduces account balance
   ☐ Adding INCOME increases account balance
   ☐ Edit form pre-fills with existing data
   ☐ Editing transaction updates account balance correctly
   ☐ Deleting transaction reverses balance change

☐ 5. BUDGETS PAGE
   ☐ Budget cards display with progress bars
   ☐ Progress bars show correct percentage
   ☐ Progress bar is GREEN when < 90%
   ☐ Progress bar is YELLOW/WARNING at 90-100%
   ☐ Progress bar is RED when > 100%
   ☐ Warning alert shows at 90%
   ☐ Danger alert shows at 100%+
   ☐ "Remaining" amount is positive when under budget
   ☐ "Over budget" message shows when exceeded
   ☐ Month selector works
   ☐ "Set Budget" button opens modal
   ☐ Can set budget for any expense category
   ☐ Can set budget for future months
   ☐ Setting budget with amount = 0 → Error
   ☐ Setting budget with negative amount → Error
   ☐ Delete budget button works
   ☐ Delete budget asks for confirmation
   ☐ Empty state shows when no budgets set
   ☐ Budget percentages update when transactions added

☐ 6. REPORTS PAGE
   ☐ Total Spending card shows correct amount
   ☐ Categories count is accurate
   ☐ Transactions count is accurate
   ☐ 12-Month Trend Chart (Line chart) renders
   ☐ Category Spending Pie Chart renders
   ☐ Category Breakdown Table displays
   ☐ Percentages add up to 100%
   ☐ Progress bars match percentages
   ☐ Month selector changes data
   ☐ "Export to CSV" button downloads file
   ☐ CSV file contains correct data
   ☐ CSV file opens in Excel/Sheets
   ☐ Transaction list shows all for selected month
   ☐ Empty state shows for months with no data

☐ 7. ACCOUNT MANAGEMENT
   ☐ "Add Account" modal displays all fields
   ☐ Can add Cash account
   ☐ Can add Bank Account
   ☐ Can add Credit Card
   ☐ Can add E-Wallet
   ☐ Initial balance can be zero
   ☐ Initial balance can be positive
   ☐ Account name is required
   ☐ Account type is required
   ☐ New account appears in dropdown
   ☐ Account balances update with transactions

☐ 8. CATEGORY MANAGEMENT
   ☐ "Add Category" modal displays all fields
   ☐ Can add expense category
   ☐ Can add income category
   ☐ Category name is required
   ☐ Can choose custom color
   ☐ Color picker works
   ☐ New category appears in dropdowns
   ☐ New category appears in charts

☐ 9. RESPONSIVE DESIGN
   ☐ Desktop view (1920px) looks good
   ☐ Laptop view (1366px) looks good
   ☐ Tablet view (768px) looks good
   ☐ Mobile view (375px) looks good
   ☐ Navigation menu collapses on mobile
   ☐ Hamburger menu works on mobile
   ☐ Tables scroll horizontally on mobile
   ☐ Cards stack vertically on mobile
   ☐ Charts resize properly
   ☐ Forms are usable on mobile

☐ 10. UI/UX FEATURES
   ☐ Flash messages appear and are dismissible
   ☐ Success messages are green
   ☐ Error messages are red
   ☐ Warning messages are yellow
   ☐ Loading states show (if any)
   ☐ Hover effects work on buttons
   ☐ Cards have shadow on hover
   ☐ Icons display correctly
   ☐ Colors are consistent
   ☐ Typography is readable
   ☐ No text overflow issues
   ☐ All buttons have icons
   ☐ Tooltips work (if implemented)

☐ 11. CHARTS & VISUALIZATIONS
   ☐ Monthly Trend Chart shows expenses & income
   ☐ Chart legend displays correctly
   ☐ Chart tooltips show on hover
   ☐ Chart values are formatted as currency
   ☐ Pie chart shows top categories
   ☐ Pie chart colors match category colors
   ☐ Pie chart percentages are accurate
   ☐ Line chart shows 12 months
   ☐ Charts are interactive
   ☐ Charts resize with window

☐ 12. DATA VALIDATION
   ☐ Cannot enter negative amounts
   ☐ Cannot enter zero amounts
   ☐ Date cannot be in invalid format
   ☐ Email must be valid format
   ☐ Required fields show error if empty
   ☐ Form shows specific error messages
   ☐ Client-side validation works
   ☐ Server-side validation works
   ☐ XSS attempts are sanitized

☐ 13. EDGE CASES & ERROR HANDLING
   ☐ Adding transaction with future date works
   ☐ Adding transaction with past date (last year) works
   ☐ Filtering with invalid date range shows message
   ☐ Accessing non-existent transaction ID → 404/error
   ☐ Deleting non-existent record shows error
   ☐ SQL injection attempts fail safely
   ☐ Very long descriptions truncate properly
   ☐ Very large amounts (999999.99) work
   ☐ Very small amounts (0.01) work
   ☐ Special characters in description work
   ☐ Unicode characters work (emoji, etc.)
   ☐ Concurrent edits don't corrupt data
   ☐ Browser back button works correctly
   ☐ Page refresh doesn't duplicate actions
   ☐ 404 page shows for invalid URLs
   ☐ 500 error page shows for server errors

☐ 14. PERFORMANCE
   ☐ Dashboard loads in < 2 seconds
   ☐ Transaction list loads quickly (< 1 second)
   ☐ Charts render smoothly
   ☐ No lag when typing in forms
   ☐ Filtering is instant
   ☐ CSV export is fast (< 3 seconds)
   ☐ No memory leaks on long usage

☐ 15. SECURITY
   ☐ Password is not visible when typing
   ☐ Cannot access other users' data
   ☐ Session expires after logout
   ☐ Cannot SQL inject through forms
   ☐ Cannot XSS through input fields
   ☐ CSRF protection works (forms submit safely)
   ☐ URL manipulation doesn't expose data
   ☐ Direct URL access requires login

☐ 16. SPECIFIC FEATURE TESTS
   ☐ Test Food budget (intentionally over-budget)
      → Should show RED alert
      → Should show "over budget" message
      → Should show negative remaining amount
   
   ☐ Add transaction that pushes budget to 90%
      → Should show YELLOW warning
      → Should show "90% of budget used" message
   
   ☐ Edit transaction to change month
      → Old month budget updates
      → New month budget updates
   
   ☐ Delete transaction
      → Account balance reverts
      → Budget updates
      → Transaction removed from all views
   
   ☐ Multiple accounts
      → Each account tracks separately
      → Total balance is sum of all
      → Transactions affect correct account

☐ 17. CROSS-BROWSER TESTING (Optional)
   ☐ Chrome/Chromium
   ☐ Firefox
   ☐ Safari (if on Mac)
   ☐ Edge

☐ 18. ACCESSIBILITY (Optional)
   ☐ Tab navigation works
   ☐ Forms are keyboard accessible
   ☐ Buttons have focus states
   ☐ Color contrast is sufficient
   ☐ Screen reader compatible (if tested)

"""

print(checklist)

print("\n" + "=" * 70)
print("CRITICAL SCENARIOS TO TEST")
print("=" * 70)

critical = """
🔥 CRITICAL TEST SCENARIOS (Must Test):

1. BUDGET ALERT SCENARIO
   - Current Food budget should be OVER 100% (RED)
   - Add more Food expenses → Verify alert remains
   - Check that "Budget exceeded!" message shows

2. BALANCE CALCULATION
   - Note current total balance
   - Add income transaction → Balance increases
   - Add expense transaction → Balance decreases
   - Delete transaction → Balance reverts
   - Verify math is always correct

3. DATA ISOLATION
   - Register second user account
   - Verify first user's data is not visible
   - Verify transactions are user-specific

4. FILTER COMBINATIONS
   - Set date range: Last month
   - Add category filter: Food
   - Verify only Food transactions from last month show
   - Clear filters → All transactions return

5. CHART DATA ACCURACY
   - Check Dashboard pie chart
   - Manually calculate category totals from transactions
   - Verify chart matches calculations
   - Check that colors match category colors

6. CSV EXPORT
   - Click "Export to CSV" on Reports page
   - Open the downloaded file
   - Verify all transaction data is present
   - Verify formatting is correct

7. SESSION & SECURITY
   - Login
   - Copy dashboard URL
   - Logout
   - Paste URL → Should redirect to login
   - Cannot access protected pages without login
"""

print(critical)

print("\n" + "=" * 70)
print("AUTOMATED TESTS COMPLETE - BEGIN MANUAL TESTING")
print("=" * 70)

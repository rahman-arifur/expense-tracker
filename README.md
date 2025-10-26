# Student Expense Tracker & Budget Analyzer

A simple, fully-functional web application for managing personal expenses and budgets. Built with **Python Flask**, **MySQL**, **Bootstrap 5**, and **Chart.js**.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)

## ✨ Features

### Core Functionality
- ✅ **User Authentication** - Secure login/register with password hashing
- ✅ **Dashboard** - Visual overview of finances with charts
- ✅ **Transaction Management** - Add, edit, delete, and filter transactions
- ✅ **Budget Management** - Set monthly budgets with alerts (90% warning, 100% exceeded)
- ✅ **Reports & Analytics** - Category breakdown and monthly trends
- ✅ **CSV Export** - Download transaction history
- ✅ **Multiple Accounts** - Track cash, bank accounts, e-wallets, etc.
- ✅ **Custom Categories** - Create personalized income/expense categories

### Visualizations
- 📊 Monthly spending trend (Bar chart)
- 🥧 Category-wise spending (Pie/Doughnut chart)
- 📈 12-month trend analysis (Line chart)
- 📉 Budget progress bars with color-coded alerts

## 🗂️ Project Structure

```
expense_tracker/
├── app.py                      # Main Flask application
├── database.py                 # Database connection & helper functions
├── requirements.txt            # Python dependencies
├── schema.sql                  # MySQL database schema
├── README.md                   # This file
├── templates/
│   ├── base.html              # Base template with navbar
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── dashboard.html         # Main dashboard
│   ├── transactions.html      # View all transactions
│   ├── add_transaction.html   # Add/edit transaction
│   ├── budgets.html           # Budget management
│   └── reports.html           # Reports & analytics
└── static/
    ├── css/
    │   └── style.css          # Custom CSS styles
    └── js/
        └── charts.js          # Chart.js configurations
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project
```bash
cd /home/tophhh/Documents/expense
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure MySQL Database

1. **Start MySQL** (if not already running):
   ```bash
   sudo systemctl start mysql
   # or
   sudo service mysql start
   ```

2. **Login to MySQL**:
   ```bash
   mysql -u root -p
   ```

3. **Create the Database**:
   ```bash
   mysql -u root -p < schema.sql
   ```
   Or manually:
   ```sql
   source /home/tophhh/Documents/expense/schema.sql
   ```

### Step 4: Configure Database Connection

Edit `database.py` and update the MySQL credentials (lines 8-14):

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',  # Change this!
    'database': 'expense_tracker',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}
```

### Step 5: Update Flask Secret Key

Edit `app.py` and change the secret key (line 12):

```python
app.secret_key = 'your-unique-secret-key-here'  # Change this!
```

### Step 6: Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### Step 7: Access the Application

1. Open your browser and navigate to: **http://localhost:5000**
2. Click **Register** to create a new account
3. Login with your credentials
4. Start tracking your expenses!

## 📱 Features Guide

### 1. Dashboard
- View total balance across all accounts
- See current month's spending
- Check budget status
- View recent transactions
- Interactive charts showing trends

### 2. Transactions
- **Add Transaction**: Record income or expenses
- **Edit/Delete**: Modify existing transactions
- **Filter**: By date range or category
- Auto-updates account balances

### 3. Budgets
- Set monthly budgets per category
- Visual progress bars
- **Warning Alert**: At 90% usage (yellow)
- **Exceeded Alert**: Over 100% (red)

### 4. Reports
- Category-wise breakdown
- 12-month trend analysis
- Export to CSV for further analysis
- Detailed transaction lists

## 🎨 Default Categories

### Expenses
- 🍔 Food
- 🚗 Transport
- 📚 Study Materials
- 🎮 Entertainment
- 📦 Others

### Income
- 💰 Allowance
- 💼 Part-time Job
- 🎓 Scholarship

*You can add custom categories anytime!*

## 🔒 Security Features

- ✅ Password hashing using Werkzeug
- ✅ SQL injection prevention (parameterized queries)
- ✅ Session-based authentication
- ✅ CSRF protection via Flask sessions
- ✅ Input validation (client & server side)

## 🛠️ Technologies Used

### Backend
- **Flask 3.0** - Python web framework
- **PyMySQL** - MySQL database connector
- **Werkzeug** - Password hashing

### Frontend
- **Bootstrap 5.3** - UI framework (CDN)
- **Chart.js 4.4** - Interactive charts (CDN)
- **Bootstrap Icons** - Icon library (CDN)
- **Vanilla JavaScript** - Client-side logic

### Database
- **MySQL 8.0** - Relational database
- 5 tables: users, categories, accounts, transactions, budgets
- Foreign key constraints for data integrity

## 📊 Database Schema

```sql
users
  ├── id (PK)
  ├── username
  ├── email (UNIQUE)
  ├── password_hash
  └── created_at

categories
  ├── id (PK)
  ├── user_id (FK -> users.id)
  ├── name
  ├── type (income/expense)
  └── color_code

accounts
  ├── id (PK)
  ├── user_id (FK -> users.id)
  ├── account_name
  ├── account_type
  └── current_balance

transactions
  ├── id (PK)
  ├── user_id (FK -> users.id)
  ├── account_id (FK -> accounts.id)
  ├── category_id (FK -> categories.id)
  ├── amount
  ├── transaction_date
  ├── description
  └── created_at

budgets
  ├── id (PK)
  ├── user_id (FK -> users.id)
  ├── category_id (FK -> categories.id)
  ├── month_year (YYYY-MM)
  └── budget_limit
```

## 🧪 Testing Checklist

- [x] User registration and login
- [x] Dashboard displays correct summary
- [x] Add/edit/delete transactions
- [x] Account balance updates automatically
- [x] Budget alerts (90% warning, 100% exceeded)
- [x] Charts render correctly
- [x] CSV export works
- [x] Responsive on mobile devices
- [x] Filter transactions by date/category
- [x] Session management (logout)

## 🐛 Troubleshooting

### Database Connection Error
```
Error: Can't connect to MySQL server
```
**Solution**: 
1. Check if MySQL is running: `sudo systemctl status mysql`
2. Verify credentials in `database.py`
3. Ensure database `expense_tracker` exists

### Port Already in Use
```
Error: Address already in use
```
**Solution**: 
```bash
# Kill process on port 5000
sudo lsof -t -i:5000 | xargs kill -9
```

### Module Not Found
```
ModuleNotFoundError: No module named 'flask'
```
**Solution**: 
```bash
pip install -r requirements.txt
```

### Charts Not Displaying
**Solution**: 
- Check browser console for errors
- Ensure Chart.js CDN is accessible
- Verify data is being passed to templates

## 📝 Usage Tips

1. **Set Budgets First**: Before tracking expenses, set realistic budgets
2. **Regular Updates**: Add transactions daily for accurate tracking
3. **Use Categories**: Properly categorize expenses for better insights
4. **Review Reports**: Check monthly reports to identify spending patterns
5. **Export Data**: Download CSV for backup or external analysis

## 🔮 Future Enhancements (Optional)

- [ ] Multi-currency support
- [ ] Recurring transactions
- [ ] Bill reminders
- [ ] Mobile app (React Native)
- [ ] Email notifications
- [ ] Shared budgets (family/roommates)
- [ ] Bank account integration
- [ ] AI spending predictions

## 📄 License

This project is created for educational purposes. Feel free to use and modify as needed.

## 👤 Author

Built with ❤️ for students to manage their finances better.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

---

**Happy Tracking! 💰📊**

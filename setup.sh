#!/bin/bash

# Student Expense Tracker - Quick Setup Script
# This script helps set up the application quickly

echo "========================================"
echo "Student Expense Tracker - Setup Script"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓${NC} Python found: $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python 3 is not installed!"
    echo "Please install Python 3.8 or higher first."
    exit 1
fi

# Check if pip is installed
echo "Checking pip installation..."
if command -v pip3 &> /dev/null; then
    echo -e "${GREEN}✓${NC} pip found"
else
    echo -e "${RED}✗${NC} pip is not installed!"
    echo "Please install pip first: sudo apt install python3-pip"
    exit 1
fi

# Check if MySQL is installed
echo "Checking MySQL installation..."
if command -v mysql &> /dev/null; then
    echo -e "${GREEN}✓${NC} MySQL found"
else
    echo -e "${YELLOW}⚠${NC} MySQL not found!"
    echo "Please install MySQL: sudo apt install mysql-server"
    exit 1
fi

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Dependencies installed successfully"
else
    echo -e "${RED}✗${NC} Failed to install dependencies"
    exit 1
fi

# Prompt for MySQL credentials
echo ""
echo "========================================"
echo "MySQL Database Setup"
echo "========================================"
echo ""
read -p "Enter MySQL root password: " -s MYSQL_PASSWORD
echo ""

# Test MySQL connection
echo "Testing MySQL connection..."
mysql -u root -p"$MYSQL_PASSWORD" -e "SELECT 1;" &> /dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} MySQL connection successful"
else
    echo -e "${RED}✗${NC} MySQL connection failed!"
    echo "Please check your MySQL password and try again."
    exit 1
fi

# Create database
echo "Creating database..."
mysql -u root -p"$MYSQL_PASSWORD" < schema.sql

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Database created successfully"
else
    echo -e "${RED}✗${NC} Failed to create database"
    exit 1
fi

# Update database.py with password
echo "Updating database configuration..."
sed -i "s/'password': ''/'password': '$MYSQL_PASSWORD'/" database.py
echo -e "${GREEN}✓${NC} Database configuration updated"

# Generate a random secret key for Flask
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
sed -i "s/your-secret-key-change-this-in-production/$SECRET_KEY/" app.py
echo -e "${GREEN}✓${NC} Flask secret key generated"

# Setup complete
echo ""
echo "========================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "========================================"
echo ""
echo "To start the application, run:"
echo -e "${YELLOW}python3 app.py${NC}"
echo ""
echo "Then open your browser and navigate to:"
echo -e "${YELLOW}http://localhost:5000${NC}"
echo ""
echo "Default login: Register a new account"
echo ""
echo "========================================"

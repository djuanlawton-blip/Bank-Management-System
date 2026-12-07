
# Bank Management System

## Project Overview

The Bank Management System is a CSC 436 Database Systems semester project. It provides two separate interfaces that allow customers and bank owners to interact with a MySQL relational database.

## Technologies Used

- HTML
- CSS
- JavaScript
- Python
- Flask
- MySQL
- MySQL Connector for Python

## Customer Features

- Access customer account information
- View account balances
- Deposit money
- Withdraw money
- View branch information

## Bank Owner Features

- View bank statistics
- Manage customers
- Manage employees
- Manage branches
- Manage supervisors
- Manage wealth managers
- Add, edit, delete, and search records

## Installation Instructions

### 1. Required Software

Install the following software:

- Python
- MySQL Server
- MySQL Workbench
- Visual Studio Code (recommended)

### 2. Download the Project

Clone the GitHub repository or download the project as a ZIP file.

Open the project folder in Visual Studio Code.

### 3. Set Up the Database

Open MySQL Workbench and connect to your local MySQL Server.

Open and execute setup_project.sql to create the bank_db database, tables, relationships, and sample records.

WARNING: Running setup_project.sql will reset any existing bank_db database.

### 4. Install Python Dependencies

Open the terminal in Visual Studio Code and run:

    py -m pip install -r requirements.txt

### 5. Run the Application

In the terminal, enter:

    py app.py

Enter your local MySQL password when prompted.

### 6. Open the Website

Open the following address in your browser:

http://127.0.0.1:5000

## Testing the Website

To access the customer portal, use the sample account number:

    500001

To access the bank owner portal, select Bank Owner from the homepage.

## Database Files

- setup_project.sql: Creates the database and inserts sample records.
- Demo_project.sql: Demonstrates SQL queries and database operations.

## Project Purpose

This project demonstrates relational database design, SQL queries, CRUD operations, primary keys, foreign keys, joins, aggregate functions, and database integration with a graphical user interface.

This application is an educational prototype using sample data. It does not implement production banking authentication or security.
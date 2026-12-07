USE bank_db;

-- Show the tables.
SHOW TABLES;

-- Show all customers.
SELECT * FROM customer;

-- Count records in each table and combine the results.
SELECT 'branch' AS table_name, COUNT(*) AS row_count FROM branch
UNION ALL SELECT 'branch_phone_num', COUNT(*) FROM branch_phone_num
UNION ALL SELECT 'supervisor', COUNT(*) FROM supervisor
UNION ALL SELECT 'supervisor_phone_num', COUNT(*) FROM supervisor_phone_num
UNION ALL SELECT 'employee', COUNT(*) FROM employee
UNION ALL SELECT 'employee_phone_num', COUNT(*) FROM employee_phone_num
UNION ALL SELECT 'wealth_manager', COUNT(*) FROM wealth_manager
UNION ALL SELECT 'customer', COUNT(*) FROM customer
UNION ALL SELECT 'customer_phone_num', COUNT(*) FROM customer_phone_num
UNION ALL SELECT 'manage_wealth', COUNT(*) FROM manage_wealth;

-- Create a loan table linked to customers.
CREATE TABLE loan (
    loan_id      INT PRIMARY KEY,
    account_num  INT,
    amount       DECIMAL(12,2),
    FOREIGN KEY (account_num) REFERENCES customer(account_num)
);

-- Add and display a loan.
INSERT INTO loan VALUES (1, 500001, 10000.00);
SELECT * FROM loan;

-- Add a status column.
ALTER TABLE loan ADD status VARCHAR(20);
SELECT * FROM loan;

-- Delete the loan table.
DROP TABLE loan;
SHOW TABLES;

-- Add and display a new customer.
INSERT INTO customer VALUES (600001, 'Jordan Ellis', 2500.00, 0, 101);
SELECT * FROM customer WHERE account_num = 600001;

-- Change the customer's balance.
UPDATE customer SET balance = 3000.00 WHERE account_num = 600001;
SELECT * FROM customer WHERE account_num = 600001;

-- Delete the customer.
DELETE FROM customer WHERE account_num = 600001;
SELECT * FROM customer WHERE account_num = 600001;

-- Show branch 101 employees, highest salary first.
SELECT name, role, salary
FROM employee
WHERE branch_id = 101
ORDER BY salary DESC;

-- Find customers with balances above the average.
SELECT name, balance
FROM customer
WHERE balance > (SELECT AVG(balance) FROM customer)
ORDER BY balance DESC;

-- Show customers and their wealth managers.
SELECT c.name AS customer, c.balance, wm.name AS wealth_manager
FROM customer c
JOIN manage_wealth mw ON c.account_num = mw.account_num
JOIN wealth_manager wm ON mw.wealth_manager_id = wm.wealth_manager_id;

-- Count customers at every branch, including empty branches.
SELECT b.branch_id, COUNT(c.account_num) AS customers
FROM branch b
LEFT JOIN customer c ON b.branch_id = c.branch_id
GROUP BY b.branch_id;

-- Show all supervisors, including those without a branch.
SELECT s.name AS supervisor, b.branch_id
FROM branch b
RIGHT JOIN supervisor s ON b.sid = s.sid;

-- Show roles with an average salary above $50,000.
SELECT role, COUNT(*) AS employees, AVG(salary) AS avg_salary
FROM employee
GROUP BY role
HAVING AVG(salary) > 50000;

-- Save a view of customers with at least $100,000.
CREATE VIEW wealthy_customers AS
SELECT account_num, name, balance
FROM customer
WHERE balance >= 100000;

-- Display the view.
SELECT * FROM wealthy_customers;

-- Add an index to help searches by balance.
CREATE INDEX idx_balance ON customer(balance);
SHOW INDEX FROM customer;

-- This negative balance would fail the CHECK constraint.
-- INSERT INTO customer VALUES (600004, 'Bad Data', -500.00, 1, 101);

-- Add a customer to existing branch 101.
INSERT INTO customer VALUES (600003, 'No Branch', 1000.00, 1, 101);

-- Begin a transaction.
START TRANSACTION;

-- Delete all customer phone records and count what remains.
DELETE FROM customer_phone_num;
SELECT COUNT(*) FROM customer_phone_num;

-- Undo the deletion and count the restored records.
ROLLBACK;
SELECT COUNT(*) FROM customer_phone_num;

-- Combine employee and customer names into one sorted list.
SELECT name, 'Employee' AS type FROM employee
UNION
SELECT name, 'Customer' FROM customer
ORDER BY name;
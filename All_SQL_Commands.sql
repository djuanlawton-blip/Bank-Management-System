DROP DATABASE IF EXISTS bank_db;
CREATE DATABASE bank_db;
USE bank_db;
 
CREATE TABLE supervisor (
    sid   INT PRIMARY KEY,
    name  VARCHAR(60),
    age   INT
);
 
CREATE TABLE supervisor_phone_num (
    phone_num  VARCHAR(15),
    sid        INT,
    PRIMARY KEY (phone_num, sid),
    FOREIGN KEY (sid) REFERENCES supervisor(sid) ON DELETE CASCADE
);
 
CREATE TABLE branch (
    branch_id      INT PRIMARY KEY,
    hours_open     VARCHAR(30),
    num_employees  INT DEFAULT 0,
    num_customers  INT DEFAULT 0,
    sid            INT,
    FOREIGN KEY (sid) REFERENCES supervisor(sid)
);
 
CREATE TABLE branch_phone_num (
    phone_num  VARCHAR(15),
    branch_id  INT,
    PRIMARY KEY (phone_num, branch_id),
    FOREIGN KEY (branch_id) REFERENCES branch(branch_id) ON DELETE CASCADE
);
 
CREATE TABLE employee (
    id           INT PRIMARY KEY,
    employee_id  VARCHAR(10) UNIQUE,
    name         VARCHAR(60),
    role         VARCHAR(30) CHECK (role IN ('Teller','Personal Banker','Loan Officer',
                     'Customer Service','Branch Operations','Wealth Manager')),
    salary       DECIMAL(10,2),
    dob          DATE,
    branch_id    INT,
    sid          INT,
    FOREIGN KEY (branch_id) REFERENCES branch(branch_id),
    FOREIGN KEY (sid) REFERENCES supervisor(sid)
);
 
CREATE TABLE employee_phone_num (
    phone_num  VARCHAR(15),
    id         INT,
    PRIMARY KEY (phone_num, id),
    FOREIGN KEY (id) REFERENCES employee(id) ON DELETE CASCADE
);
 
CREATE TABLE wealth_manager (
    wealth_manager_id  INT PRIMARY KEY,
    name               VARCHAR(60),
    num_customers      INT DEFAULT 0,
    money_managed      DECIMAL(14,2) DEFAULT 0,
    id                 INT,
    FOREIGN KEY (id) REFERENCES employee(id)
);
 
CREATE TABLE customer (
    account_num        INT PRIMARY KEY,
    name               VARCHAR(60),
    balance            DECIMAL(14,2) CHECK (balance >= 0),
    length_of_service  INT,
    branch_id          INT,
    FOREIGN KEY (branch_id) REFERENCES branch(branch_id)
);
 
CREATE TABLE customer_phone_num (
    phone_num    VARCHAR(15),
    account_num  INT,
    PRIMARY KEY (phone_num, account_num),
    FOREIGN KEY (account_num) REFERENCES customer(account_num) ON DELETE CASCADE
);
 
CREATE TABLE manage_wealth (
    wealth_manager_id  INT,
    account_num        INT,
    PRIMARY KEY (wealth_manager_id, account_num),
    FOREIGN KEY (wealth_manager_id) REFERENCES wealth_manager(wealth_manager_id),
    FOREIGN KEY (account_num) REFERENCES customer(account_num) ON DELETE CASCADE
);
 
INSERT INTO supervisor (sid, name, age) VALUES
  (1,'Lucas Nguyen',61),
  (2,'Megan Sullivan',45),
  (3,'Olivia Brennan',59),
  (4,'Grace Ortiz',51),
  (5,'Daniel Nguyen',40),
  (6,'Maya Diaz',54),
  (7,'Aisha Barros',44);
 
INSERT INTO supervisor_phone_num (phone_num, sid) VALUES
  ('401-425-8359',1),
  ('401-803-5557',1),
  ('401-977-3615',2),
  ('401-548-5552',3),
  ('401-359-4527',3),
  ('401-304-2519',4),
  ('401-589-2584',4),
  ('401-552-5333',5),
  ('401-244-8527',5),
  ('401-587-2291',6),
  ('401-843-6925',7),
  ('401-791-4150',7);
 
INSERT INTO branch (branch_id, hours_open, sid) VALUES
  (101,'9:00 AM - 5:00 PM',1),
  (102,'9:00 AM - 5:00 PM',2),
  (103,'8:30 AM - 5:30 PM',3),
  (104,'9:00 AM - 6:00 PM',4),
  (105,'9:00 AM - 5:00 PM',5),
  (106,'8:30 AM - 5:30 PM',6),
  (107,'9:00 AM - 5:00 PM',1),
  (108,'8:00 AM - 4:00 PM',2);
 
INSERT INTO branch_phone_num (phone_num, branch_id) VALUES
  ('401-664-6977',101),
  ('401-579-6820',102),
  ('401-886-5374',103),
  ('401-899-2169',104),
  ('401-823-3803',104),
  ('401-946-5010',105),
  ('401-367-8573',105),
  ('401-476-4598',106),
  ('401-532-1916',107),
  ('401-434-1525',107),
  ('401-610-5386',108);
 
INSERT INTO employee (id, employee_id, name, role, salary, dob, branch_id, sid) VALUES
  (1,'E-1001','Maya Morales','Teller',41500,'2002-12-11',101,1),
  (2,'E-1002','Olivia Sullivan','Teller',44500,'1995-03-09',101,1),
  (3,'E-1003','Simon Ortiz','Personal Banker',64000,'2001-09-09',101,1),
  (4,'E-1004','Sadie Morales','Customer Service',42500,'1989-04-05',101,1),
  (5,'E-1005','Ryan Shah','Wealth Manager',96000,'1969-02-05',101,1),
  (6,'E-1006','Diana Medeiros','Teller',39000,'1990-07-20',102,2),
  (7,'E-1007','Lucas Kowalski','Teller',42000,'2001-01-22',102,2),
  (8,'E-1008','Lucas Fischer','Personal Banker',64500,'1983-11-11',102,2),
  (9,'E-1009','Julia Dunn','Customer Service',43000,'1976-08-01',102,2),
  (10,'E-1010','Sean Dunn','Loan Officer',68000,'1998-02-28',102,2),
  (11,'E-1011','Ryan Kowalski','Branch Operations',61500,'1975-06-25',102,2),
  (12,'E-1012','Rafael Nguyen','Wealth Manager',125000,'1966-10-11',102,2),
  (13,'E-1013','Derek Flynn','Teller',44000,'1985-04-02',103,3),
  (14,'E-1014','Liam Kowalski','Teller',39500,'1971-12-16',103,3),
  (15,'E-1015','Jasper Barros','Personal Banker',64500,'1974-03-22',103,3),
  (16,'E-1016','Simon Hughes','Customer Service',38500,'1982-09-28',103,3),
  (17,'E-1017','Nora Gallo','Wealth Manager',125500,'1978-12-10',103,3),
  (18,'E-1018','Jordan Kim','Teller',46500,'1994-02-08',104,4),
  (19,'E-1019','Elena Ortiz','Teller',43500,'1967-10-18',104,4),
  (20,'E-1020','Emily Diaz','Personal Banker',55500,'1966-02-23',104,4),
  (21,'E-1021','Sadie Sullivan','Customer Service',37000,'1968-06-03',104,4),
  (22,'E-1022','Noah Flynn','Loan Officer',71000,'1997-04-18',104,4),
  (23,'E-1023','Jasper Novak','Wealth Manager',128000,'1996-04-26',104,4),
  (24,'E-1024','Rosa Shah','Teller',39500,'1972-11-14',105,5),
  (25,'E-1025','Ethan Russo','Teller',44500,'1995-12-02',105,5),
  (26,'E-1026','Caleb Rossi','Personal Banker',58500,'1987-02-08',105,5),
  (27,'E-1027','Nina Moreau','Customer Service',45000,'1994-03-14',105,5),
  (28,'E-1028','Maria Lopez','Wealth Manager',120500,'1981-02-15',105,5),
  (29,'E-1029','Maya Tanaka','Teller',40500,'1992-08-16',106,6),
  (30,'E-1030','Ivy Ahmed','Teller',39000,'1976-07-01',106,6),
  (31,'E-1031','Rafael Silva','Personal Banker',67000,'1995-05-14',106,6),
  (32,'E-1032','Emily Doyle','Customer Service',39000,'1984-04-02',106,6),
  (33,'E-1033','Miles Medeiros','Loan Officer',64000,'1969-10-16',106,6),
  (34,'E-1034','Nina Kim','Teller',39000,'1998-02-28',107,1),
  (35,'E-1035','Derek Tanaka','Teller',47500,'1970-11-28',107,1),
  (36,'E-1036','Sofia Romano','Personal Banker',54000,'2002-04-19',107,1),
  (37,'E-1037','Brandon Ahmed','Customer Service',37500,'1992-11-19',107,1),
  (38,'E-1038','Felix Okafor','Wealth Manager',103500,'1986-04-09',107,1);
 
INSERT INTO employee_phone_num (phone_num, id) VALUES
  ('401-860-5915',1),
  ('401-668-6180',1),
  ('401-209-8508',2),
  ('401-776-2638',3),
  ('401-275-9808',3),
  ('401-718-5345',4),
  ('401-557-2127',5),
  ('401-578-5669',6),
  ('401-648-9900',7),
  ('401-509-9666',8),
  ('401-208-5905',8),
  ('401-306-3200',9),
  ('401-470-2891',9),
  ('401-960-3546',10),
  ('401-488-4450',11),
  ('401-551-4335',12),
  ('401-903-5325',12),
  ('401-700-5114',13),
  ('401-252-2512',13),
  ('401-633-5533',14),
  ('401-245-1058',14),
  ('401-989-3143',15),
  ('401-468-3647',16),
  ('401-959-8239',16),
  ('401-922-8007',17),
  ('401-774-1158',17),
  ('401-277-3442',18),
  ('401-236-7049',19),
  ('401-796-3426',19),
  ('401-330-1685',20),
  ('401-573-1653',21),
  ('401-415-5088',22),
  ('401-305-6794',23),
  ('401-773-7658',23),
  ('401-967-3532',24),
  ('401-442-3662',24),
  ('401-622-1406',25),
  ('401-954-6442',26),
  ('401-885-5065',27),
  ('401-363-2771',28),
  ('401-239-8711',29),
  ('401-404-8541',30),
  ('401-512-4728',31),
  ('401-224-4164',32),
  ('401-536-5564',33),
  ('401-485-6753',34),
  ('401-721-7548',35),
  ('401-895-9785',35),
  ('401-228-2889',36),
  ('401-382-5349',37),
  ('401-311-8119',38);
 
INSERT INTO wealth_manager (wealth_manager_id, name, id) VALUES
  (11,'Ryan Shah',5),
  (12,'Rafael Nguyen',12),
  (13,'Nora Gallo',17),
  (14,'Jasper Novak',23),
  (15,'Maria Lopez',28),
  (16,'Felix Okafor',38);
 
INSERT INTO customer (account_num, name, balance, length_of_service, branch_id) VALUES
  (500001,'Sadie Walsh',15228.09,12,101),
  (500002,'Sofia Shah',9326.26,0,101),
  (500003,'Zoe Gallo',38760.89,13,101),
  (500004,'Omar Romano',847449.57,10,101),
  (500005,'Lauren Novak',6200.86,10,101),
  (500006,'Noah Rossi',460437.96,13,101),
  (500007,'Tyler Romano',18354.19,18,101),
  (500008,'James Costa',725334.07,9,101),
  (500009,'Tessa Quinn',975046.77,14,101),
  (500010,'Leah Lopez',24658.56,9,102),
  (500011,'Omar Lopez',30472.93,26,102),
  (500012,'Lauren Diaz',11464.98,25,102),
  (500013,'Fatima Hayes',175646.66,19,102),
  (500014,'Paige Flynn',3727.55,6,102),
  (500015,'Nora Sullivan',18584.97,4,102),
  (500016,'Hannah Shah',514.77,7,102),
  (500017,'Diana Russo',1155864.34,17,102),
  (500018,'Wesley Okafor',1040753.16,25,102),
  (500019,'Brandon Ferreira',25611.55,19,102),
  (500020,'Camila Murphy',1102197.47,23,103),
  (500021,'Fatima Moreau',21740.83,24,103),
  (500022,'Derek Moreau',23389.51,14,103),
  (500023,'Andre Park',450014.56,10,103),
  (500024,'Ava Diaz',4097.58,12,103),
  (500025,'Liam Novak',33981.51,13,103),
  (500026,'Emily Hughes',639220.52,26,103),
  (500027,'Kevin Flynn',1100080.40,12,103),
  (500028,'Sean Burke',45265.91,27,103),
  (500029,'Jordan Morales',40156.04,7,103),
  (500030,'Ivy Park',659924.09,21,103),
  (500031,'Noah Romano',40384.15,17,104),
  (500032,'Aisha Lopez',563721.27,20,104),
  (500033,'Nina Russo',1060193.92,8,104),
  (500034,'Tessa Park',372243.30,24,104),
  (500035,'Paige Ahmed',13536.75,26,104),
  (500036,'Marcus Reyes',170352.45,7,104),
  (500037,'Sofia Nguyen',37553.88,7,104),
  (500038,'Ava Sullivan',171399.02,4,104),
  (500039,'Maya Quinn',5712.10,22,104),
  (500040,'Lucas Murphy',537339.93,9,104),
  (500041,'Hugo Tanaka',44604.36,22,105),
  (500042,'Fatima Brennan',771702.75,22,105),
  (500043,'Chloe Flynn',40851.50,25,105),
  (500044,'Molly Kim',709382.51,16,105),
  (500045,'Paige Morales',854.14,3,105),
  (500046,'Wesley Silva',530297.44,13,105),
  (500047,'Andre Romano',697834.08,25,105),
  (500048,'Andre Doyle',22447.72,27,106),
  (500049,'Megan Ferreira',1131352.97,7,106),
  (500050,'Hugo Park',27460.32,0,106),
  (500051,'Rafael Hughes',15769.43,11,106),
  (500052,'Megan Barros',16501.18,0,106),
  (500053,'Derek Novak',9372.94,15,106),
  (500054,'Jasper Morales',11725.47,14,106),
  (500055,'Jordan Tanaka',4693.30,22,106),
  (500056,'Molly Hayes',847158.02,17,106),
  (500057,'Omar Reyes',20567.81,22,106),
  (500058,'Elena Walsh',14891.25,23,106),
  (500059,'Nina Rossi',930025.12,6,107),
  (500060,'Victor Brennan',13452.86,26,107),
  (500061,'Tyler Costa',388857.32,0,107),
  (500062,'Sofia Russo',6294.34,17,107),
  (500063,'Rafael Brennan',1141294.10,27,107),
  (500064,'Bianca Ferreira',448556.29,10,107),
  (500065,'Bianca Walsh',203945.55,26,107),
  (500066,'Marcus Silva',666333.89,4,107);
 
INSERT INTO customer_phone_num (phone_num, account_num) VALUES
  ('401-511-2395',500001),
  ('401-454-2940',500001),
  ('401-982-7818',500002),
  ('401-820-4697',500002),
  ('401-589-8381',500003),
  ('401-653-5871',500003),
  ('401-639-6003',500004),
  ('401-782-1986',500004),
  ('401-957-2625',500005),
  ('401-981-4404',500005),
  ('401-416-5335',500006),
  ('401-876-2330',500006),
  ('401-445-3847',500007),
  ('401-276-3564',500008),
  ('401-202-7693',500008),
  ('401-905-8699',500009),
  ('401-233-4792',500010),
  ('401-923-5632',500011),
  ('401-664-2166',500012),
  ('401-903-4824',500012),
  ('401-840-4241',500013),
  ('401-317-9922',500014),
  ('401-863-3441',500015),
  ('401-345-2169',500016),
  ('401-369-6039',500017),
  ('401-966-5728',500018),
  ('401-649-3037',500018),
  ('401-905-5982',500019),
  ('401-612-5460',500020),
  ('401-712-9847',500020),
  ('401-648-2317',500021),
  ('401-240-8078',500022),
  ('401-952-6280',500022),
  ('401-456-1423',500023),
  ('401-293-4750',500023),
  ('401-789-1339',500024),
  ('401-983-5415',500024),
  ('401-241-3870',500025),
  ('401-681-9502',500025),
  ('401-652-5557',500026),
  ('401-385-8141',500026),
  ('401-703-2494',500027),
  ('401-681-6700',500027),
  ('401-541-6260',500028),
  ('401-307-3634',500029),
  ('401-537-7744',500029),
  ('401-707-5722',500030),
  ('401-878-7561',500030),
  ('401-237-8451',500031),
  ('401-290-6153',500031),
  ('401-531-2899',500032),
  ('401-726-1018',500033),
  ('401-755-8569',500034),
  ('401-623-1888',500034),
  ('401-730-6927',500035),
  ('401-974-9167',500036),
  ('401-840-8242',500036),
  ('401-408-5375',500037),
  ('401-334-5719',500038),
  ('401-648-8941',500038),
  ('401-229-4920',500039),
  ('401-362-6091',500040),
  ('401-764-1224',500040),
  ('401-617-2527',500041),
  ('401-430-2858',500041),
  ('401-320-3522',500042),
  ('401-933-5781',500043),
  ('401-922-5479',500044),
  ('401-625-8905',500044),
  ('401-449-8483',500045),
  ('401-348-7284',500046),
  ('401-395-9327',500046),
  ('401-339-2143',500047),
  ('401-482-7798',500047),
  ('401-719-5377',500048),
  ('401-489-5891',500049),
  ('401-793-9022',500050),
  ('401-352-8316',500050),
  ('401-695-6654',500051),
  ('401-540-9903',500051),
  ('401-666-6272',500052),
  ('401-914-4912',500053),
  ('401-592-4826',500054),
  ('401-620-1715',500054),
  ('401-962-8749',500055),
  ('401-590-7325',500056),
  ('401-879-3492',500056),
  ('401-237-3068',500057),
  ('401-804-6439',500058),
  ('401-302-8213',500058),
  ('401-738-8486',500059),
  ('401-939-3361',500060),
  ('401-870-3529',500061),
  ('401-680-5342',500062),
  ('401-838-7512',500063),
  ('401-282-6383',500064),
  ('401-890-9742',500064),
  ('401-524-8994',500065),
  ('401-236-2121',500066),
  ('401-440-5708',500066);
 
INSERT INTO manage_wealth (wealth_manager_id, account_num) VALUES
  (11,500006),
  (11,500009),
  (11,500013),
  (11,500049),
  (12,500013),
  (12,500017),
  (12,500018),
  (13,500023),
  (13,500026),
  (13,500030),
  (13,500034),
  (13,500049),
  (14,500032),
  (14,500034),
  (14,500038),
  (14,500040),
  (15,500032),
  (15,500040),
  (15,500044),
  (15,500046),
  (16,500059),
  (16,500061),
  (16,500063),
  (16,500064),
  (16,500065),
  (16,500066);
 
UPDATE branch b
SET num_employees = (SELECT COUNT(*) FROM employee e WHERE e.branch_id = b.branch_id),
    num_customers = (SELECT COUNT(*) FROM customer c WHERE c.branch_id = b.branch_id);
 
UPDATE wealth_manager wm
SET num_customers = (SELECT COUNT(*) FROM manage_wealth mw WHERE mw.wealth_manager_id = wm.wealth_manager_id),
    money_managed = (SELECT COALESCE(SUM(c.balance), 0)
                     FROM manage_wealth mw JOIN customer c ON c.account_num = mw.account_num
                     WHERE mw.wealth_manager_id = wm.wealth_manager_id);
                     
                     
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

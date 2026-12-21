CREATE database borrowbuddy;
SHOW databases;
USE borrowbuddy;

-- USERS TABLE
CREATE TABLE Users(
  user_id INT auto_increment PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  );
  

SHOW TABLES;
SELECT *FROM USERS;

-- ITEMS TABLE CREATE

CREATE TABLE Items (
 item_id INT auto_increment PRIMARY KEY,
 user_id INT NOT NULL,
 item_name VARCHAR (100) NOT NULL,
 description TEXT,
 status VARCHAR(20) DEFAULT 'Available',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (user_id) REFERENCES Users(user_id)
 );

 SHOW TABLES;
 SELECT * FROM ITEMS;
 
 -- Borrow requests ki details store karne k liy

 CREATE TABLE Borrow_Requests (
   request_id INT auto_increment PRIMARY KEY,
   item_id INT NOT NULL,
   borrower_id INT NOT NULL,
   status VARCHAR(20) DEFAULT 'PENDING',
   request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
   FOREIGN KEY(item_id) REFERENCES Items(item_id),
   FOREIGN KEY(borrower_id) REFERENCES Users(user_id)
   );
   
   SHOW TABLES;
   SELECT * FROM BORROW_REQUESTS;
   
   
   INSERT INTO users(name, email, password_hash)
    VALUES
    ('Pallavi', 'pallavi12th2020@gmail.com', 'pallavi@123'),
    ('shreya','shreya@gamil.com', 'shrey@234'),
    ('Prince','prince@gmail.com','prince@209');

    
SELECT * FROM users;
    
CREATE TABLE Categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL
);


ALTER TABLE Items
ADD category_id INT;


ALTER TABLE Items
ADD FOREIGN KEY (category_id)
REFERENCES Categories(category_id);

-- Inserting categories
INSERT INTO Categories (category_name)
VALUES
('Sports'),
('Electronics Gadgets'),
('EGD Instruments'),
('Health & First Aid');

SELECT *FROM Categories;

-- Add new columns to Items table

ALTER TABLE Items
ADD COLUMN type VARCHAR(30);
ALTER TABLE Items
ADD COLUMN item_condition VARCHAR(30);
ALTER TABLE Items
ADD COLUMN availability BOOLEAN DEFAULT TRUE;


SELECT *FROM categories;

ALTER TABLE Items
DROP FOREIGN KEY Items_ibfk_2;

-- update category id as per getAPI
UPDATE Categories
SET category_id = CASE
    WHEN category_id = 1 THEN 101
    WHEN category_id = 2 THEN 201
    WHEN category_id = 3 THEN 301
    WHEN category_id = 4 THEN 401
END
WHERE category_id IN (1, 2, 3, 4);


ALTER TABLE Items
ADD CONSTRAINT fk_items_category
FOREIGN KEY (category_id)
REFERENCES Categories(category_id);

-- instert values in items table at sports category
INSERT INTO Items
(item_id, user_id, item_name, category_id, type,
 item_condition, availability)

VALUES
(1, 1, 'Football', 101, 'borrowable', 'Good', TRUE),
(2, 1, 'Badminton Racket', 101, 'borrowable', 'Good', TRUE),
(3, 1, 'Shuttle', 101, 'borrowable', 'Good', TRUE),
(4, 1, 'Chess Board', 101, 'borrowable', 'Good', TRUE),
(5, 1, 'Chess pieces', 101, 'borrowable', 'Good', TRUE),
(6, 1, 'Carrom Board', 101, 'borrowable', 'Good', TRUE),
(7, 1, 'Carrom coins', 101, 'borrowable', 'Good', TRUE),
(8, 1, 'Table Tennis', 101, 'borrowable', 'Good', TRUE),
(9, 1, 'Tennis Ball', 101, 'borrowable', 'Good', TRUE),
(10, 1, 'Volleyball', 101, 'borrowable', 'Good', TRUE),
(11, 1, 'Cricket Bat', 101, 'borrowable', 'Good', TRUE),
(12, 1, 'Skipping Rope', 101, 'borrowable', 'Good', TRUE),
(13, 1, 'Basketball', 101, 'borrowable', 'Good', TRUE),
(14, 1, 'Cricket Stumps', 101, 'borrowable', 'Good', TRUE),
(15, 1, 'Cricket Ball', 101, 'consumable', 'Good', TRUE);

SELECT *FROM Items;

-- insert values in items table at Electronics Gadgets category

INSERT INTO Items
(user_id, item_name, category_id, `type`,
 item_condition, availability)

VALUES
(1, 'Headphones', 201, 'borrowable', 'Good', TRUE),
(1, 'Mouse', 201, 'borrowable', 'Good', TRUE),
(1, 'Keyboard', 201, 'borrowable', 'Good', TRUE),
(1, 'Laptop', 201, 'borrowable', 'Good', TRUE),
(1, 'Charging Cable', 201, 'borrowable', 'Good', TRUE),
(1, 'Charging Adapter', 201, 'borrowable', 'Good', TRUE),
(1, 'Extension Cord', 201, 'borrowable', 'Good', TRUE),
(1, 'Power Bank', 201, 'borrowable', 'Good', TRUE),
(1, 'Wired Earphone', 201, 'borrowable', 'Good', TRUE),
(1, 'Wireless Earbud', 201, 'borrowable', 'Good', TRUE);

-- to display electronics and gadgets
SELECT *FROM Items WHERE category_id =201;

-- insert values in items table at EGD Instrument category
INSERT INTO Items
(user_id, item_name, category_id, type, item_condition, availability)
VALUES
(1, 'Drawing Board', 301, 'borrowable', 'Good', TRUE),
(1, 'Mini Drafter', 301, 'borrowable', 'Good', TRUE),
(1, 'Compass', 301, 'borrowable', 'Good', TRUE),
(1, 'Set Squares', 301, 'borrowable', 'Good', TRUE),
(1, 'Drawing Scale', 301, 'borrowable', 'Good', TRUE),
(1, 'Protractor', 301, 'borrowable', 'Good', TRUE),
(1, 'Drawing Pencils', 301, 'consumable', 'New', TRUE),
(1, 'Drawing Templates', 301, 'borrowable', 'Good', TRUE),
(1, 'Eraser and Sharpener', 301, 'consumable', 'New', TRUE),
(1, 'Instrument Box', 301, 'borrowable', 'Good', TRUE),
(1, 'French Curve', 301, 'borrowable', 'Good', TRUE),
(1, 'Drawing Sheets', 301, 'consumable', 'New', TRUE);

-- to display 
SELECT *FROM Items WHERE category_id =301;


-- insert values in items table at health & first aid category

INSERT INTO Items
(user_id, item_name, category_id, type, item_condition, availability)
VALUES
(1, 'Bandage', 401, 'consumable', 'New', TRUE),
(1, 'Thermometer', 401, 'borrowable', 'Good', TRUE),
(1, 'Gauze Dressing', 401, 'consumable', 'New', TRUE),
(1, 'Cotton Roll', 401, 'consumable', 'New', TRUE),
(1, 'Hot Water Bag', 401, 'borrowable', 'Good', TRUE),
(1, 'Ice Pack', 401, 'borrowable', 'Good', TRUE),
(1, 'Headache Balm', 401, 'pharmacy_only', 'New', FALSE),
(1, 'Pain Relief Spray', 401, 'pharmacy_only', 'New', FALSE),
(1, 'Fever Medicines', 401, 'pharmacy_only', 'New', FALSE),
(1, 'Stomach Pain Medicines', 401, 'pharmacy_only', 'New', FALSE),
(1, 'Headache Medicines', 401, 'pharmacy_only', 'New', FALSE),
(1, 'Vomiting Medicines', 401, 'pharmacy_only', 'New', FALSE);

-- Add category-wise item ID
ALTER TABLE Items
ADD COLUMN category_item_id INT;

-- Assign category-wise IDs
UPDATE Items i
JOIN (
    SELECT item_id,
           ROW_NUMBER() OVER (
               PARTITION BY category_id
               ORDER BY item_id
           ) AS new_id
    FROM Items
) temp ON i.item_id = temp.item_id
SET i.category_item_id = temp.new_id;

-- Ensure category-wise IDs are unique
ALTER TABLE Items
ADD CONSTRAINT unique_category_item
UNIQUE (category_id, category_item_id);

-- to display
SELECT *FROM Items WHERE category_id =401;


SHOW TABLES;
DESCRIBE borrow_requests;
SHOW CREATE TABLE borrow_requests;

-- to verify relationship 
SELECT
    CONSTRAINT_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
AND TABLE_NAME = 'borrow_requests'
AND REFERENCED_TABLE_NAME IS NOT NULL;

-- to veirfy relationsship
SELECT
    CONSTRAINT_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
AND TABLE_NAME = 'items'
AND REFERENCED_TABLE_NAME IS NOT NULL;

-- to verify
SELECT
    c.category_name,
    c.category_id,
    COUNT(i.item_id) AS total_items
FROM categories c
LEFT JOIN items i
ON c.category_id = i.category_id
GROUP BY c.category_id, c.category_name
ORDER BY c.category_id;

ALTER TABLE Borrow_Requests
ADD COLUMN borrow_date DATE,
ADD COLUMN return_date DATE,
ADD COLUMN actual_return_date DATE;

DESCRIBE users;
 
SELECT user_id, name, email, created_at
FROM users;
CREATE DATABASE restaurant_db;
USE restaurant_db;

-- USERS TABLE
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255),
    role ENUM('user','admin') DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- MENU TABLE
CREATE TABLE menu (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(150),
    description TEXT,
    price DECIMAL(10,2),
    category VARCHAR(100),
    image VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ORDERS TABLE
CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    total_amount DECIMAL(10,2),
    status ENUM('Pending','Preparing','Ready','Delivered') DEFAULT 'Pending',
    payment_method VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ORDER ITEMS TABLE
CREATE TABLE order_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    menu_id INT,
    quantity INT,
    price DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_id) REFERENCES menu(id)
);

INSERT INTO menu (name, description, price, category, image) VALUES

('Margherita Pizza',
 'Classic Italian pizza topped with fresh mozzarella basil.',
 299.00,
 'Pizza',
 '/static/images/pizza.avif'),

('Farmhouse Pizza',
 'Loaded with capsicum, onion, mushrooms & olives.',
 399.00,
 'Pizza',
 '/static/images/farm.avif'),

('Cheese Burst Pizza',
 'Extra cheesy delight with molten cheese center.',
 449.00,
 'Pizza',
 '/static/images/cheese.avif'),

('Veg Burger',
 'Crispy veg patty with fresh lettuce and mayo.',
 149.00,
 'Burger',
 '/static/images/burger.avif'),

('Chicken Burger',
 'Juicy grilled chicken patty with special sauce.',
 199.00,
 'Burger',
 '/static/images/chickenburger.avif'),

('Paneer Tikka',
 'Spicy grilled paneer cubes with Indian spices.',
 249.00,
 'Indian',
 '/static/images/paneer.avif'),

('Butter Chicken',
 'Creamy tomato gravy with tender chicken pieces.',
 349.00,
 'Indian',
 '/static/images/butter.avif'),

('Veg Biryani',
 'Aromatic basmati rice with mixed vegetables.',
 229.00,
 'Indian',
 '/static/images/biryani.avif'),

('Chicken Biryani',
 'Spicy dum-style biryani with tender chicken.',
 299.00,
 'Indian',
 '/static/images/chikenbiryani.avif'),

('White Sauce Pasta',
 'Creamy Alfredo pasta with herbs & veggies.',
 219.00,
 'Pasta',
 '/static/images/pasta.avif'),

('Chocolate Brownie',
 'Warm chocolate brownie with choco chips.',
 129.00,
 'Dessert',
 '/static/images/brownie.avif'),

('Strawberry Milkshake',
 'Fresh strawberry milkshake topped with cream.',
 119.00,
 'Beverage',
 '/static/images/milkshake.avif');
 


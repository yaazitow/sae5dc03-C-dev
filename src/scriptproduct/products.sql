DROP TABLE IF EXISTS product_category;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS products;

-- Table des produits
CREATE TABLE products (
    id CHAR(10) PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    price INTEGER NOT NULL CHECK (price >= 0)
);

-- Table des catégories
CREATE TABLE categories (
    name VARCHAR(25) UNIQUE NOT NULL PRIMARY KEY,
    description TEXT
);

-- Table d'association
CREATE TABLE product_category (
    product VARCHAR(10) REFERENCES products(id) ON DELETE CASCADE,
    category VARCHAR(25) REFERENCES categories(name) ON DELETE CASCADE,
    PRIMARY KEY (product, category)
);

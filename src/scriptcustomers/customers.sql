DROP TABLE IF EXISTS customers;
CREATE TABLE customers(
    name VARCHAR(255) NOT NULL ,
    phone VARCHAR(10),
    email VARCHAR(50) NOT NULL ,
    address TEXT,
    city VARCHAR(50),
    postalzip VARCHAR(5),
    password VARCHAR(60) NOT NULL,
    id INTEGER PRIMARY KEY NOT NULL
);
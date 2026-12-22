CREATE DATABASE IF NOT EXISTS bank;
USE bank;

CREATE TABLE users (
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
);

CREATE TABLE accounts (
    acc_no INT AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL,
    holder_name VARCHAR(100) NOT NULL,
    pin VARCHAR(255) NOT NULL,
    balance DECIMAL(12,2) DEFAULT 0.00
);
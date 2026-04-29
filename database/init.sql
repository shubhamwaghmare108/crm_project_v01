DROP DATABASE IF EXISTS course_db;
CREATE DATABASE course_db;
USE course_db;

-- CONTACTS
CREATE TABLE contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    number VARCHAR(20),
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- DELETED RECORDS
CREATE TABLE deleted_records (
    id INT,
    name VARCHAR(100),
    email VARCHAR(100),
    number VARCHAR(20),
    message TEXT,
    created_at TIMESTAMP,
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_by VARCHAR(100)
);

-- UPDATED RECORDS
CREATE TABLE updated_records (
    id INT,
    old_name VARCHAR(100),
    new_name VARCHAR(100),
    old_email VARCHAR(100),
    new_email VARCHAR(100),
    old_number VARCHAR(20),
    new_number VARCHAR(20),
    old_message TEXT,
    new_message TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by VARCHAR(100)
);

-- USERS
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

DELIMITER $$

-- DELETE TRIGGER
CREATE TRIGGER before_contact_delete
BEFORE DELETE ON contacts
FOR EACH ROW
BEGIN
    INSERT INTO deleted_records (
        id, name, email, number, message,
        created_at, deleted_by
    )
    VALUES (
        OLD.id, OLD.name, OLD.email,
        OLD.number, OLD.message,
        OLD.created_at, @logged_user
    );
END$$

-- UPDATE TRIGGER
CREATE TRIGGER before_contact_update
BEFORE UPDATE ON contacts
FOR EACH ROW
BEGIN
    INSERT INTO updated_records (
        id,
        old_name, new_name,
        old_email, new_email,
        old_number, new_number,
        old_message, new_message,
        updated_by
    )
    VALUES (
        OLD.id,
        OLD.name, NEW.name,
        OLD.email, NEW.email,
        OLD.number, NEW.number,
        OLD.message, NEW.message,
        @logged_user
    );
END$$

DELIMITER ;
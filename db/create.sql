/*
    Create DB for tricount app
    Generated from cm.puml
*/

DROP DATABASE IF EXISTS tricount;
CREATE DATABASE IF NOT EXISTS tricount
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE tricount;

-- Table: users
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    userId INT NOT NULL AUTO_INCREMENT,
    userName VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    createdAt TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (userId)
); 

-- Table: trips
DROP TABLE IF EXISTS trips;
CREATE TABLE trips (
    tripId INT NOT NULL AUTO_INCREMENT,
    tripName VARCHAR(255) NOT NULL, 
    ownerId INT NOT NULL,
    currency VARCHAR(10) DEFAULT 'EUR',
    startDate DATE,
    endDate DATE,
    createdAt TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (tripId),
    CONSTRAINT fk_trips_owner FOREIGN KEY (ownerId) REFERENCES users(userId) ON DELETE CASCADE
);

-- Table: trip_members
DROP TABLE IF EXISTS trip_members;
CREATE TABLE trip_members (
    tripMemberId INT NOT NULL AUTO_INCREMENT,
    userId INT NOT NULL,
    tripId INT NOT NULL,
    joinedAt TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (tripMemberId),
    CONSTRAINT fk_tm_user FOREIGN KEY (userId) REFERENCES users(userId) ON DELETE CASCADE,
    CONSTRAINT fk_tm_trip FOREIGN KEY (tripId) REFERENCES trips(tripId) ON DELETE CASCADE,
    UNIQUE(userId, tripId)
); 

-- Table: payments
DROP TABLE IF EXISTS payments;
CREATE TABLE payments (
    paymentId INT NOT NULL AUTO_INCREMENT,
    userId INT NOT NULL,
    tripId INT NOT NULL,
    createdBy INT NOT NULL, 
    amount DECIMAL(12,2) NOT NULL,
    name VARCHAR(255),
    description TEXT DEFAULT NULL,
    createdAt TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (paymentId),
    CONSTRAINT fk_payments_user FOREIGN KEY (userId) REFERENCES users(userId) ON DELETE CASCADE,
    CONSTRAINT fk_payments_trip FOREIGN KEY (tripId) REFERENCES trips(tripId) ON DELETE CASCADE
);

-- Table: payment_splits
DROP TABLE IF EXISTS payment_splits;
CREATE TABLE payment_splits (
    paymentSplitId INT NOT NULL AUTO_INCREMENT,
    paymentId INT NOT NULL,
    userId INT NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (paymentSplitId),
    CONSTRAINT fk_ps_payment FOREIGN KEY (paymentId) REFERENCES payments(paymentId) ON DELETE CASCADE,
    CONSTRAINT fk_ps_user FOREIGN KEY (userId) REFERENCES users(userId) ON DELETE CASCADE
);


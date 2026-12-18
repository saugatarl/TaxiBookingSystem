-- Requires MySQL 8.0.16 or newer
CREATE DATABASE IF NOT EXISTS taxi_booking;
USE taxi_booking;

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone CHAR(10) NOT NULL UNIQUE,
    password_hash VARCHAR(200) NOT NULL,
    role ENUM('customer', 'driver', 'admin') NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (TRIM(full_name) <> ''),
    CHECK (email LIKE '%_@_%._%'),
    CHECK (phone REGEXP '^[0-9]{10}$')
);

CREATE TABLE IF NOT EXISTS drivers (
    user_id INT PRIMARY KEY,
    license_number VARCHAR(30) NOT NULL UNIQUE,
    CHECK (TRIM(license_number) <> ''),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS fare_rates (
    vehicle_type VARCHAR(20) PRIMARY KEY,
    base_fare DECIMAL(8,2) NOT NULL,
    rate_per_km DECIMAL(8,2) NOT NULL,
    CHECK (base_fare >= 0),
    CHECK (rate_per_km > 0)
);

CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    driver_id INT NOT NULL UNIQUE,
    registration_number VARCHAR(30) NOT NULL UNIQUE,
    model VARCHAR(60) NOT NULL,
    vehicle_type VARCHAR(20) NOT NULL,
    UNIQUE (vehicle_id, driver_id),
    CHECK (TRIM(registration_number) <> ''),
    CHECK (TRIM(model) <> ''),
    FOREIGN KEY (driver_id) REFERENCES drivers(user_id) ON DELETE CASCADE,
    FOREIGN KEY (vehicle_type) REFERENCES fare_rates(vehicle_type)
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    driver_id INT NULL,
    vehicle_id INT NULL,
    vehicle_type VARCHAR(20) NOT NULL,
    pickup_location VARCHAR(150) NOT NULL,
    destination VARCHAR(150) NOT NULL,
    distance_km DECIMAL(6,2) NOT NULL,
    fare DECIMAL(10,2) NOT NULL,
    status ENUM('Pending', 'Accepted', 'Started', 'Completed', 'Cancelled')
        NOT NULL DEFAULT 'Pending',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    accepted_at DATETIME NULL,
    started_at DATETIME NULL,
    completed_at DATETIME NULL,
    cancelled_at DATETIME NULL,

    -- These are NULL for finished rides, so UNIQUE only limits active ones
    active_customer_id INT GENERATED ALWAYS AS
        (IF(status IN ('Pending', 'Accepted', 'Started'), customer_id, NULL)) VIRTUAL,
    active_driver_id INT GENERATED ALWAYS AS
        (IF(status IN ('Accepted', 'Started'), driver_id, NULL)) VIRTUAL,
    UNIQUE (active_customer_id),
    UNIQUE (active_driver_id),

    CHECK (TRIM(pickup_location) <> ''),
    CHECK (TRIM(destination) <> ''),
    CHECK (LOWER(TRIM(pickup_location)) <> LOWER(TRIM(destination))),
    CHECK (distance_km > 0 AND distance_km <= 500),
    CHECK (fare > 0),
    CHECK ((driver_id IS NULL) = (vehicle_id IS NULL)),
    CHECK (
        (status = 'Pending' AND driver_id IS NULL)
        OR (status IN ('Accepted', 'Started', 'Completed') AND driver_id IS NOT NULL)
        OR status = 'Cancelled'
    ),

    FOREIGN KEY (customer_id) REFERENCES users(user_id),
    FOREIGN KEY (driver_id) REFERENCES drivers(user_id),
    FOREIGN KEY (vehicle_id, driver_id) REFERENCES vehicles(vehicle_id, driver_id),
    FOREIGN KEY (vehicle_type) REFERENCES fare_rates(vehicle_type)
);

CREATE TABLE IF NOT EXISTS ride_rejections (
    booking_id INT NOT NULL,
    driver_id INT NOT NULL,
    rejected_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (booking_id, driver_id),
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    FOREIGN KEY (driver_id) REFERENCES drivers(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL UNIQUE,
    amount DECIMAL(10,2) NOT NULL,
    method ENUM('Cash', 'Online') NOT NULL,
    status ENUM('Pending', 'Paid') NOT NULL DEFAULT 'Pending',
    paid_at DATETIME NULL,
    CHECK (amount > 0),
    CHECK ((status = 'Paid') = (paid_at IS NOT NULL)),
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

INSERT IGNORE INTO fare_rates (vehicle_type, base_fare, rate_per_km) VALUES
    ('Taxi Lite', 50, 30),
    ('Taxi Premium', 80, 45);
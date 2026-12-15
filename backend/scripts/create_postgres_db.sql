<<<<<<< HEAD
CREATE USER fakelens
WITH PASSWORD 'fakelens_dev_password';
CREATE DATABASE fakelens
OWNER fakelens
ENCODING 'UTF8';
GRANT ALL PRIVILEGES ON DATABASE fakelens TO fakelens;
=======
-- Run as PostgreSQL superuser

-- 1. Create database user
CREATE USER fakelens
WITH PASSWORD 'fakelens_dev_password';

-- 2. Create database with fakelens as owner
CREATE DATABASE fakelens
OWNER fakelens
ENCODING 'UTF8';

-- 3. Grant database privileges
GRANT ALL PRIVILEGES ON DATABASE fakelens TO fakelens;
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

CREATE USER fakelens
WITH PASSWORD 'fakelens_dev_password';
CREATE DATABASE fakelens
OWNER fakelens
ENCODING 'UTF8';
GRANT ALL PRIVILEGES ON DATABASE fakelens TO fakelens;

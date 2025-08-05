CREATE DATABASE IF NOT EXISTS b2b_leads;
USE b2b_leads;

CREATE TABLE IF NOT EXISTS leads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    job_title VARCHAR(255),
    email VARCHAR(255) UNIQUE,
    company VARCHAR(255),
    phone VARCHAR(50),
    company_website TEXT,
    source_url TEXT,
    scrape_date DATE,
    industry VARCHAR(100)
);
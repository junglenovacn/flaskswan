DROP TABLE IF EXISTS user;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS news;
DROP TABLE IF EXISTS contact;
DROP TABLE IF EXISTS site_config;

CREATE TABLE user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0
);

CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    price REAL,
    image TEXT,
    category TEXT,
    created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT,
    author TEXT,
    created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE contact (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    message TEXT,
    created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE site_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_name TEXT DEFAULT '企业网站',
    site_desc TEXT,
    address TEXT,
    phone TEXT,
    email TEXT,
    about_content TEXT
);

INSERT INTO user (username, password, is_admin) VALUES ('admin', 'pbkdf2:sha256:600000$admin$admin_hash_placeholder', 1);
INSERT INTO site_config (site_name, site_desc, address, phone, email, about_content) 
VALUES ('天鹅科技', '专业的企业解决方案提供商', '北京市朝阳区科技园区', '010-12345678', 'contact@swan.com', '天鹅科技成立于2020年，是一家专注于企业信息化解决方案的高科技公司。');

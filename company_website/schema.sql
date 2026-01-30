-- 初始化数据库
-- 删除任何现有数据并创建空表

DROP TABLE IF EXISTS admin;
DROP TABLE IF EXISTS company_info;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS news;
DROP TABLE IF EXISTS message;

CREATE TABLE admin (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL
);

CREATE TABLE company_info (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  description TEXT,
  address TEXT,
  phone TEXT,
  email TEXT,
  website TEXT,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE product (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  description TEXT,
  image TEXT,
  price REAL,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE news (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  content TEXT,
  image TEXT,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE message (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT,
  phone TEXT,
  subject TEXT,
  content TEXT NOT NULL,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  is_read INTEGER DEFAULT 0
);

-- 插入默认管理员账户 (密码: admin123)
INSERT INTO admin (username, password) VALUES ('admin', 'pbkdf2:sha256:260000$salt$hash');

-- 插入默认公司信息
INSERT INTO company_info (name, description, address, phone, email, website) 
VALUES ('示例科技有限公司', '我们是一家专注于创新技术的企业，致力于为客户提供高质量的产品和服务。', 
        '北京市朝阳区科技园区123号', '010-12345678', 'info@example.com', 'www.example.com');
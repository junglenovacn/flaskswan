-- 企业网站数据库初始化脚本
-- 删除现有数据并创建新表

DROP TABLE IF EXISTS user;
DROP TABLE IF EXISTS company_info;
DROP TABLE IF EXISTS news;
DROP TABLE IF EXISTS news_category;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS product_category;
DROP TABLE IF EXISTS service;
DROP TABLE IF EXISTS message;
DROP TABLE IF EXISTS banner;
DROP TABLE IF EXISTS page;

-- 用户表（管理员）
CREATE TABLE user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  email TEXT,
  is_admin INTEGER DEFAULT 1,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 公司信息表
CREATE TABLE company_info (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  slogan TEXT,
  description TEXT,
  address TEXT,
  phone TEXT,
  email TEXT,
  logo TEXT,
  icp TEXT,
  copyright TEXT,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 新闻分类表
CREATE TABLE news_category (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  sort_order INTEGER DEFAULT 0
);

-- 新闻表
CREATE TABLE news (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id INTEGER,
  title TEXT NOT NULL,
  summary TEXT,
  content TEXT NOT NULL,
  cover_image TEXT,
  author TEXT,
  views INTEGER DEFAULT 0,
  is_published INTEGER DEFAULT 1,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES news_category (id)
);

-- 产品分类表
CREATE TABLE product_category (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  description TEXT,
  sort_order INTEGER DEFAULT 0
);

-- 产品表
CREATE TABLE product (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id INTEGER,
  name TEXT NOT NULL,
  description TEXT,
  content TEXT,
  price REAL,
  cover_image TEXT,
  images TEXT,  -- JSON格式存储多张图片
  is_featured INTEGER DEFAULT 0,
  is_published INTEGER DEFAULT 1,
  sort_order INTEGER DEFAULT 0,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES product_category (id)
);

-- 服务表
CREATE TABLE service (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  icon TEXT,
  summary TEXT,
  content TEXT NOT NULL,
  sort_order INTEGER DEFAULT 0,
  is_published INTEGER DEFAULT 1,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 留言表
CREATE TABLE message (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  phone TEXT,
  email TEXT,
  company TEXT,
  content TEXT NOT NULL,
  is_read INTEGER DEFAULT 0,
  reply TEXT,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  replied_at TIMESTAMP
);

-- 轮播图表
CREATE TABLE banner (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT,
  subtitle TEXT,
  image TEXT NOT NULL,
  link TEXT,
  sort_order INTEGER DEFAULT 0,
  is_published INTEGER DEFAULT 1,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 单页面表（关于我们、联系我们等）
CREATE TABLE page (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  content TEXT NOT NULL,
  template TEXT DEFAULT 'page',
  is_published INTEGER DEFAULT 1,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 插入默认数据
INSERT INTO user (username, password, email) VALUES 
('admin', 'pbkdf2:sha256:600000$example$hash', 'admin@example.com');

INSERT INTO company_info (name, slogan, description, address, phone, email, copyright) VALUES 
('创新科技有限公司', '科技引领未来，创新驱动发展', '我们是一家专注于技术创新的企业，致力于为客户提供优质的产品和服务。', '北京市朝阳区科技园区88号', '400-888-8888', 'contact@example.com', '© 2024 创新科技有限公司 版权所有');

INSERT INTO news_category (name, slug, sort_order) VALUES 
('公司新闻', 'company-news', 1),
('行业动态', 'industry-news', 2),
('技术文章', 'tech-articles', 3);

INSERT INTO product_category (name, slug, description, sort_order) VALUES 
('智能硬件', 'smart-hardware', '各类智能硬件产品', 1),
('软件服务', 'software-services', '企业软件解决方案', 2),
('咨询服务', 'consulting', '专业技术咨询服务', 3);

INSERT INTO page (title, slug, content) VALUES 
('关于我们', 'about', '<h2>公司简介</h2><p>创新科技有限公司成立于2010年，是一家专注于技术创新的高新技术企业。</p><h2>企业文化</h2><p>诚信、创新、合作、共赢</p><h2>发展历程</h2><p>2010年 - 公司成立<br>2015年 - 获得高新技术企业认证<br>2020年 - 业务覆盖全国</p>'),
('联系我们', 'contact', '<h2>联系方式</h2><p>地址：北京市朝阳区科技园区88号</p><p>电话：400-888-8888</p><p>邮箱：contact@example.com</p><h2>在线留言</h2><p>请填写右侧表单，我们会尽快与您联系。</p>');

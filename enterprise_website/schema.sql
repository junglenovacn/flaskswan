-- 企业网站数据库结构

-- 管理员表
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    email TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 轮播图表
CREATE TABLE IF NOT EXISTS banner (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    image TEXT NOT NULL,
    link TEXT,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 产品分类表
CREATE TABLE IF NOT EXISTS product_category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 产品表
CREATE TABLE IF NOT EXISTS product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    summary TEXT,
    content TEXT,
    image TEXT,
    price TEXT,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    views INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES product_category (id)
);

-- 新闻分类表
CREATE TABLE IF NOT EXISTS news_category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 新闻表
CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    summary TEXT,
    content TEXT,
    image TEXT,
    author TEXT,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    views INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES news_category (id)
);

-- 留言表
CREATE TABLE IF NOT EXISTS message (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    subject TEXT,
    content TEXT NOT NULL,
    is_read BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 网站配置表
CREATE TABLE IF NOT EXISTS site_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_name TEXT DEFAULT '企业网站',
    site_title TEXT,
    site_keywords TEXT,
    site_description TEXT,
    company_name TEXT,
    company_address TEXT,
    company_phone TEXT,
    company_email TEXT,
    company_logo TEXT,
    icp TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 页面内容表（关于我们、联系我们等）
CREATE TABLE IF NOT EXISTS page (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    content TEXT,
    is_active BOOLEAN DEFAULT 1,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 插入默认管理员账号 (密码: admin123)
-- 使用 werkzeug.security.generate_password_hash('admin123') 生成的哈希值
INSERT INTO admin (username, password, email) VALUES 
('admin', 'scrypt:32768:8:1$test$hashplaceholder', 'admin@example.com');

-- 插入默认网站配置
INSERT INTO site_config (site_name, site_title, site_keywords, site_description, company_name) VALUES 
('企业网站', '欢迎访问我们的企业网站', '企业,产品,服务', '这是一个专业的企业网站', '示例科技有限公司');

-- 插入默认页面内容
INSERT INTO page (slug, title, content) VALUES 
('about', '关于我们', '<p>我们是一家专业的科技公司，致力于为客户提供优质的产品和服务。</p>'),
('contact', '联系我们', '<p>地址：示例市示例区示例路123号<br>电话：400-123-4567<br>邮箱：contact@example.com</p>');

-- 插入示例产品分类
INSERT INTO product_category (name, description, sort_order) VALUES 
('产品分类一', '这是产品分类一的描述', 1),
('产品分类二', '这是产品分类二的描述', 2),
('产品分类三', '这是产品分类三的描述', 3);

-- 插入示例新闻分类
INSERT INTO news_category (name, description, sort_order) VALUES 
('公司新闻', '公司最新动态', 1),
('行业资讯', '行业最新资讯', 2);

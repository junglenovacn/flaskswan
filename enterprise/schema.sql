DROP TABLE IF EXISTS admin;
DROP TABLE IF EXISTS category;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS news;
DROP TABLE IF EXISTS message;
DROP TABLE IF EXISTS page;
DROP TABLE IF EXISTS banner;

CREATE TABLE admin (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL
);

CREATE TABLE category (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  sort INTEGER DEFAULT 0,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE product (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  image TEXT,
  description TEXT,
  content TEXT,
  price REAL DEFAULT 0,
  sort INTEGER DEFAULT 0,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES category (id)
);

CREATE TABLE news (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  summary TEXT,
  content TEXT,
  image TEXT,
  views INTEGER DEFAULT 0,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE message (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT,
  phone TEXT,
  company TEXT,
  content TEXT NOT NULL,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE page (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  content TEXT,
  updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE banner (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT,
  image TEXT NOT NULL,
  link TEXT,
  sort INTEGER DEFAULT 0,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO admin (username, password) VALUES ('admin', 'pbkdf2:sha256:600000$admin$0c0918a80b8b47091596b8dd86f02b8c8e591f91c999f89d3e0e5327bd66d9ce');

INSERT INTO page (slug, title, content) VALUES 
('about', '关于我们', '<h2>公司简介</h2><p>欢迎访问我们的企业网站！我们是一家专注于为客户提供优质产品和服务的公司。</p><p>公司成立以来，始终秉承"质量第一、客户至上"的经营理念，不断创新和完善产品与服务。</p><h3>我们的使命</h3><p>为客户创造价值，为员工创造机会，为社会创造财富。</p><h3>我们的愿景</h3><p>成为行业领先的企业，打造国际知名品牌。</p><h3>核心价值观</h3><ul><li>诚信经营</li><li>创新发展</li><li>合作共赢</li><li>追求卓越</li></ul>'),
('contact', '联系方式', '<h2>联系我们</h2><p><strong>公司地址：</strong>北京市朝阳区科技园区100号</p><p><strong>联系电话：</strong>400-888-8888</p><p><strong>传真号码：</strong>010-88888888</p><p><strong>电子邮箱：</strong>contact@company.com</p><p><strong>邮政编码：</strong>100000</p><h3>工作时间</h3><p>周一至周五：9:00 - 18:00</p><p>周六、周日及法定节假日休息</p>');

INSERT INTO category (name, sort) VALUES 
('电子产品', 1),
('机械设备', 2),
('办公用品', 3);

INSERT INTO product (category_id, name, image, description, content, price, sort) VALUES 
(1, '智能手表', '/static/images/product1.jpg', '一款功能强大的智能手表，支持心率监测、运动追踪等功能', '<h2>智能手表详细介绍</h2><p>这款智能手表采用最新的科技，配备高清触摸屏，支持多种运动模式。</p><h3>产品特点</h3><ul><li>心率监测</li><li>睡眠监测</li><li>运动追踪</li><li>消息提醒</li><li>防水设计</li></ul>', 999.00, 1),
(1, '无线耳机', '/static/images/product2.jpg', '高品质无线蓝牙耳机，音质出色，佩戴舒适', '<h2>无线耳机详细介绍</h2><p>采用先进的降噪技术，为您带来沉浸式音频体验。</p><h3>产品参数</h3><ul><li>蓝牙5.0</li><li>续航30小时</li><li>快速充电</li><li>触控操作</li></ul>', 599.00, 2),
(2, '工业机器人', '/static/images/product3.jpg', '高精度工业机器人，自动化生产的好帮手', '<h2>工业机器人详细介绍</h2><p>适用于各种工业自动化场景，提高生产效率。</p>', 50000.00, 1),
(3, '多功能打印机', '/static/images/product4.jpg', '打印、复印、扫描三合一功能', '<h2>多功能打印机详情</h2><p>高效办公的理想选择。</p>', 2999.00, 1);

INSERT INTO news (title, summary, content, views) VALUES 
('公司新产品发布会圆满成功', '我们于昨日成功举办了年度新品发布会，发布了多款创新产品。', '<h2>新品发布会盛况</h2><p>本次发布会吸引了行业内外众多嘉宾和媒体的关注，展示了公司最新研发的多款创新产品。</p><p>公司CEO在发布会上发表了主题演讲，阐述了公司的发展战略和未来规划。</p>', 128),
('荣获年度最佳企业称号', '在刚刚结束的行业评选中，我司荣获年度最佳企业称号。', '<h2>荣誉见证实力</h2><p>此次获奖是对公司全体员工努力工作的肯定，也是对我们产品质量和服务水平的认可。</p><p>我们将以此为契机，继续为客户提供更优质的产品和服务。</p>', 89),
('参加国际展会取得丰硕成果', '我司代表团参加了国际行业展会，获得多项合作意向。', '<h2>走向国际市场</h2><p>在本次展会上，我们展示了多款具有国际竞争力的产品，吸引了众多海外客户的关注。</p>', 67);

INSERT INTO banner (title, image, link, sort) VALUES 
('欢迎光临', '/static/images/banner1.jpg', '/', 1),
('新品上市', '/static/images/banner2.jpg', '/products/', 2),
('联系我们', '/static/images/banner3.jpg', '/contact/', 3);

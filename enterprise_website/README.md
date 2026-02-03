# 小型企业网站系统

基于 Flask 框架开发的小型企业网站系统，具备前台展示和后台管理功能。

## 功能特性

### 前台功能
- **首页**: 轮播图展示、公司简介、产品展示、新闻动态
- **关于我们**: 公司介绍页面
- **产品中心**: 产品分类展示、产品详情
- **新闻资讯**: 新闻分类、新闻列表、新闻详情
- **联系我们**: 联系表单、在线留言

### 后台管理
- **控制台**: 数据统计、快捷操作
- **轮播图管理**: 添加、编辑、删除轮播图
- **产品管理**: 产品增删改查、产品分类管理
- **新闻管理**: 新闻增删改查、新闻分类管理
- **留言管理**: 查看、删除留言
- **页面管理**: 编辑关于我们、联系我们等页面
- **网站设置**: 网站基本信息、公司信息、SEO设置
- **管理员**: 登录、修改密码

## 技术栈

- **后端**: Flask 3.x
- **数据库**: SQLite
- **前端**: HTML5, CSS3, JavaScript
- **模板引擎**: Jinja2

## 安装运行

### 1. 安装依赖

```bash
cd enterprise_website
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python init_db.py
```

### 3. 运行项目

```bash
python run.py
```

访问 http://localhost:5000 查看网站

### 4. 后台管理

访问 http://localhost:5000/auth/login

默认管理员账号：
- 用户名: `admin`
- 密码: `admin123`

## 项目结构

```
enterprise_website/
├── blueprints/          # 蓝图模块
│   ├── __init__.py
│   ├── auth.py         # 认证相关
│   ├── front.py        # 前台页面
│   └── admin.py        # 后台管理
├── static/             # 静态文件
│   ├── css/           # 样式文件
│   ├── js/            # JavaScript文件
│   └── uploads/       # 上传文件
├── templates/          # 模板文件
│   ├── admin/         # 后台模板
│   └── front/         # 前台模板
├── __init__.py        # 应用工厂
├── db.py              # 数据库操作
├── schema.sql         # 数据库结构
├── init_db.py         # 初始化脚本
├── run.py             # 启动脚本
├── requirements.txt   # 依赖列表
└── README.md          # 项目说明
```

## 数据库表结构

- **admin**: 管理员表
- **banner**: 轮播图表
- **product_category**: 产品分类表
- **product**: 产品表
- **news_category**: 新闻分类表
- **news**: 新闻表
- **message**: 留言表
- **site_config**: 网站配置表
- **page**: 页面内容表

## 使用说明

### 添加轮播图
1. 登录后台管理
2. 进入"轮播图管理"
3. 点击"添加轮播图"
4. 上传图片并填写信息

### 添加产品
1. 登录后台管理
2. 进入"产品管理"
3. 点击"添加产品"
4. 填写产品信息并上传图片

### 发布新闻
1. 登录后台管理
2. 进入"新闻管理"
3. 点击"发布新闻"
4. 填写新闻内容

### 查看留言
1. 登录后台管理
2. 进入"留言管理"
3. 点击"查看"按钮查看留言详情

## 注意事项

1. 首次运行前请先执行 `init_db.py` 初始化数据库
2. 上传的图片保存在 `static/uploads/` 目录
3. 建议定期备份数据库文件 `instance/enterprise.sqlite`
4. 生产环境请修改 `SECRET_KEY` 配置

## 许可证

MIT License

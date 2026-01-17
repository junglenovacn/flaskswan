# 企业网站系统

基于Flask框架开发的小型企业网站系统，包含前台展示和后台管理功能。

## 功能特性

### 前台功能
- 首页：展示热门产品和最新新闻
- 关于我们：公司介绍
- 产品中心：产品列表和详情展示，支持分类筛选
- 新闻动态：新闻列表和详情展示
- 联系我们：留言表单

### 后台管理
- 仪表盘：数据统计概览
- 产品管理：增删改查产品信息
- 新闻管理：增删改查新闻文章
- 留言管理：查看和删除用户留言
- 用户认证：登录/注册功能

## 技术栈
- Python 3.10+
- Flask 3.2.0
- SQLite数据库
- Jinja2模板引擎
- HTML/CSS

## 安装和运行

### 1. 初始化数据库
```bash
flask --app company_website init-db
```

### 2. 运行应用
```bash
flask --app company_website run
```

或者使用Python运行：
```bash
python run.py
```

### 3. 访问网站
- 前台：http://127.0.0.1:5000/
- 后台登录：http://127.0.0.1:5000/auth/login

## 默认管理员账号
首次使用需要注册管理员账号：
访问 http://127.0.0.1:5000/auth/register 进行注册

## 项目结构
```
company_website/
├── __init__.py          # 应用工厂
├── db.py                # 数据库管理
├── auth.py              # 认证模块
├── admin.py             # 后台管理模块
├── main.py              # 前台展示模块
├── schema.sql           # 数据库结构
├── config.py            # 配置文件
├── static/              # 静态资源
│   └── css/
│       └── style.css    # 样式文件
└── templates/           # 模板文件
    ├── main/            # 前台模板
    ├── admin/           # 后台模板
    └── auth/            # 认证模板
```

## 数据库表结构
- user：用户表
- product：产品表
- news：新闻表
- message：留言表

## 开发说明
- 使用Blueprints组织模块
- 使用SQLite作为数据库
- 密码使用werkzeug.security进行加密
- 支持session管理用户登录状态

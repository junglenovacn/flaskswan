# Flask企业网站系统

一个基于Flask框架的完整企业网站系统，包含前台展示和后台管理功能。

## 功能特性

### 前台功能
- 首页产品展示
- 关于我们页面
- 产品分类浏览
- 产品详情页
- 联系我们留言

### 后台管理
- 用户登录认证
- 产品管理（添加、编辑、删除）
- 分类管理（添加、编辑、删除）
- 留言管理
- 关于我们内容管理
- 博客文章管理

## 技术栈

- **后端框架**: Flask 3.0+
- **数据库**: SQLite
- **模板引擎**: Jinja2
- **前端样式**: 自定义CSS

## 项目结构

```
flaskswan/
├── flaskr/                 # Flask应用目录
│   ├── __init__.py         # 应用工厂
│   ├── db.py               # 数据库管理
│   ├── main.py             # 前台路由
│   ├── admin.py            # 后台管理
│   ├── auth.py             # 用户认证
│   ├── blog.py             # 博客功能
│   ├── schema.sql          # 数据库结构
│   ├── static/             # 静态文件
│   │   └── style.css       # 样式文件
│   └── templates/           # 模板文件
│       ├── base.html        # 前台基础模板
│       ├── admin/           # 后台模板
│       ├── main/           # 前台模板
│       ├── auth/           # 认证模板
│       └── blog/           # 博客模板
├── requirements.txt        # 依赖文件
├── README.md              # 项目说明
└── start_server.bat       # 启动脚本
```

## 安装与运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
flask --app flaskr init-db
```

### 3. 运行应用

**Windows:**
```bash
start_server.bat
```

**Linux/Mac:**
```bash
flask --app flaskr run
```

### 4. 访问应用

- 前台: http://127.0.0.1:5000
- 后台: http://127.0.0.1:5000/admin

默认管理员账号：
- 用户名: admin
- 密码: admin123

## 数据库初始化

数据库结构定义在 `flaskr/schema.sql` 中，包含以下表：

- `user` - 用户表
- `category` - 产品分类表
- `product` - 产品表
- `about` - 关于我们表
- `contact` - 联系留言表
- `post` - 博客文章表

初始数据：
- 1个管理员账号
- 2个产品分类
- 2个示例产品
- 1个关于我们内容

## 开发说明

### 添加新功能

1. 在 `flaskr/` 目录下创建新的Python模块
2. 在模块中定义Blueprint
3. 在 `flaskr/__init__.py` 中注册Blueprint
4. 创建对应的模板文件

### 修改样式

编辑 `flaskr/static/style.css` 文件。

## 许可证

BSD-3-Clause License

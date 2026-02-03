import sqlite3
from datetime import datetime

import click
from flask import current_app
from flask import g


def get_db():
    """获取数据库连接"""
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"], detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    """关闭数据库连接"""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """初始化数据库"""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db_command():
    """清空现有数据并创建新表"""
    init_db()
    click.echo("数据库初始化完成。")


def init_app(app):
    """注册数据库函数到 Flask 应用"""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)


# 数据库操作辅助函数
class Model:
    """基础模型类"""
    
    @classmethod
    def get_db(cls):
        return get_db()
    
    @classmethod
    def execute(cls, sql, params=()):
        db = cls.get_db()
        return db.execute(sql, params)
    
    @classmethod
    def fetchone(cls, sql, params=()):
        return cls.execute(sql, params).fetchone()
    
    @classmethod
    def fetchall(cls, sql, params=()):
        return cls.execute(sql, params).fetchall()
    
    @classmethod
    def commit(cls):
        cls.get_db().commit()


class Admin(Model):
    """管理员模型"""
    table = "admin"
    
    @classmethod
    def get_by_username(cls, username):
        return cls.fetchone(
            f"SELECT * FROM {cls.table} WHERE username = ?", (username,)
        )
    
    @classmethod
    def get_by_id(cls, id):
        return cls.fetchone(
            f"SELECT * FROM {cls.table} WHERE id = ?", (id,)
        )


class Banner(Model):
    """轮播图模型"""
    table = "banner"
    
    @classmethod
    def get_active(cls):
        return cls.fetchall(
            f"SELECT * FROM {cls.table} WHERE is_active = 1 ORDER BY sort_order ASC"
        )
    
    @classmethod
    def get_all(cls):
        return cls.fetchall(
            f"SELECT * FROM {cls.table} ORDER BY sort_order ASC"
        )


class ProductCategory(Model):
    """产品分类模型"""
    table = "product_category"
    
    @classmethod
    def get_all(cls):
        return cls.fetchall(
            f"SELECT * FROM {cls.table} ORDER BY sort_order ASC"
        )


class Product(Model):
    """产品模型"""
    table = "product"
    
    @classmethod
    def get_active(cls, limit=None):
        sql = f"""SELECT p.*, c.name as category_name 
                   FROM {cls.table} p 
                   JOIN product_category c ON p.category_id = c.id 
                   WHERE p.is_active = 1 
                   ORDER BY p.sort_order ASC, p.created_at DESC"""
        if limit:
            sql += f" LIMIT {limit}"
        return cls.fetchall(sql)
    
    @classmethod
    def get_by_category(cls, category_id):
        return cls.fetchall(
            f"""SELECT p.*, c.name as category_name 
                FROM {cls.table} p 
                JOIN product_category c ON p.category_id = c.id 
                WHERE p.category_id = ? AND p.is_active = 1 
                ORDER BY p.sort_order ASC, p.created_at DESC""",
            (category_id,)
        )
    
    @classmethod
    def get_by_id(cls, id):
        return cls.fetchone(
            f"""SELECT p.*, c.name as category_name 
                FROM {cls.table} p 
                JOIN product_category c ON p.category_id = c.id 
                WHERE p.id = ?""",
            (id,)
        )
    
    @classmethod
    def increment_views(cls, id):
        cls.execute(
            f"UPDATE {cls.table} SET views = views + 1 WHERE id = ?",
            (id,)
        )
        cls.commit()


class NewsCategory(Model):
    """新闻分类模型"""
    table = "news_category"
    
    @classmethod
    def get_all(cls):
        return cls.fetchall(
            f"SELECT * FROM {cls.table} ORDER BY sort_order ASC"
        )


class News(Model):
    """新闻模型"""
    table = "news"
    
    @classmethod
    def get_active(cls, limit=None):
        sql = f"""SELECT n.*, c.name as category_name 
                   FROM {cls.table} n 
                   JOIN news_category c ON n.category_id = c.id 
                   WHERE n.is_active = 1 
                   ORDER BY n.created_at DESC"""
        if limit:
            sql += f" LIMIT {limit}"
        return cls.fetchall(sql)
    
    @classmethod
    def get_by_category(cls, category_id, limit=None):
        sql = f"""SELECT n.*, c.name as category_name 
                   FROM {cls.table} n 
                   JOIN news_category c ON n.category_id = c.id 
                   WHERE n.category_id = ? AND n.is_active = 1 
                   ORDER BY n.created_at DESC"""
        if limit:
            sql += f" LIMIT {limit}"
        return cls.fetchall(sql, (category_id,))
    
    @classmethod
    def get_by_id(cls, id):
        return cls.fetchone(
            f"""SELECT n.*, c.name as category_name 
                FROM {cls.table} n 
                JOIN news_category c ON n.category_id = c.id 
                WHERE n.id = ?""",
            (id,)
        )
    
    @classmethod
    def increment_views(cls, id):
        cls.execute(
            f"UPDATE {cls.table} SET views = views + 1 WHERE id = ?",
            (id,)
        )
        cls.commit()


class Message(Model):
    """留言模型"""
    table = "message"
    
    @classmethod
    def get_all(cls):
        return cls.fetchall(
            f"SELECT * FROM {cls.table} ORDER BY created_at DESC"
        )
    
    @classmethod
    def get_unread(cls):
        return cls.fetchall(
            f"SELECT * FROM {cls.table} WHERE is_read = 0 ORDER BY created_at DESC"
        )


class SiteConfig(Model):
    """网站配置模型"""
    table = "site_config"
    
    @classmethod
    def get(cls):
        return cls.fetchone(f"SELECT * FROM {cls.table} LIMIT 1")


class Page(Model):
    """页面内容模型"""
    table = "page"
    
    @classmethod
    def get_by_slug(cls, slug):
        return cls.fetchone(
            f"SELECT * FROM {cls.table} WHERE slug = ? AND is_active = 1",
            (slug,)
        )

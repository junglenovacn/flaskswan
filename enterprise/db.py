import sqlite3
from datetime import datetime
import click
from flask import current_app
from flask import g


def get_db():
    """连接到应用程序配置的数据库。每个请求的连接是唯一的，
    如果再次调用将重用连接。
    """
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"], detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(e=None):
    """如果此请求已连接数据库，则关闭连接。"""
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    """清除现有数据并创建新表。"""
    db = get_db()

    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db_command():
    """清除现有数据并创建新表。"""
    init_db()
    click.echo("数据库初始化完成。")


# 注册SQLite类型转换器
sqlite3.register_converter("timestamp", lambda v: datetime.fromisoformat(v.decode()))


def init_app(app):
    """将数据库函数注册到Flask应用。由应用工厂调用。"""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)


# 数据库辅助函数

class Model:
    """基础模型类"""
    
    @classmethod
    def get_db(cls):
        return get_db()
    
    @classmethod
    def find_by_id(cls, table, id):
        """根据ID查找记录"""
        db = get_db()
        return db.execute(f"SELECT * FROM {table} WHERE id = ?", (id,)).fetchone()
    
    @classmethod
    def find_all(cls, table, order_by="id DESC", limit=None):
        """查找所有记录"""
        db = get_db()
        sql = f"SELECT * FROM {table} ORDER BY {order_by}"
        if limit:
            sql += f" LIMIT {limit}"
        return db.execute(sql).fetchall()
    
    @classmethod
    def delete(cls, table, id):
        """删除记录"""
        db = get_db()
        db.execute(f"DELETE FROM {table} WHERE id = ?", (id,))
        db.commit()


class CompanyInfo(Model):
    """公司信息模型"""
    table = "company_info"
    
    @classmethod
    def get(cls):
        """获取公司信息（只有一条记录）"""
        db = get_db()
        return db.execute(f"SELECT * FROM {cls.table} ORDER BY id LIMIT 1").fetchone()
    
    @classmethod
    def update(cls, data):
        """更新公司信息"""
        db = get_db()
        info = cls.get()
        if info:
            fields = []
            values = []
            for key, value in data.items():
                fields.append(f"{key} = ?")
                values.append(value)
            values.append(info["id"])
            db.execute(
                f"UPDATE {cls.table} SET {', '.join(fields)}, updated = CURRENT_TIMESTAMP WHERE id = ?",
                values
            )
            db.commit()


class News(Model):
    """新闻模型"""
    table = "news"
    
    @classmethod
    def get_list(cls, category_id=None, limit=None, published_only=True):
        """获取新闻列表"""
        db = get_db()
        sql = f"""
            SELECT n.*, nc.name as category_name 
            FROM {cls.table} n 
            LEFT JOIN news_category nc ON n.category_id = nc.id
            WHERE 1=1
        """
        params = []
        if published_only:
            sql += " AND n.is_published = 1"
        if category_id:
            sql += " AND n.category_id = ?"
            params.append(category_id)
        sql += " ORDER BY n.created DESC"
        if limit:
            sql += f" LIMIT {limit}"
        return db.execute(sql, params).fetchall()
    
    @classmethod
    def get_by_id(cls, id, published_only=True):
        """根据ID获取新闻"""
        db = get_db()
        sql = f"""
            SELECT n.*, nc.name as category_name 
            FROM {cls.table} n 
            LEFT JOIN news_category nc ON n.category_id = nc.id
            WHERE n.id = ?
        """
        if published_only:
            sql += " AND n.is_published = 1"
        return db.execute(sql, (id,)).fetchone()
    
    @classmethod
    def increment_views(cls, id):
        """增加浏览量"""
        db = get_db()
        db.execute(f"UPDATE {cls.table} SET views = views + 1 WHERE id = ?", (id,))
        db.commit()


class Product(Model):
    """产品模型"""
    table = "product"
    
    @classmethod
    def get_list(cls, category_id=None, featured_only=False, limit=None, published_only=True):
        """获取产品列表"""
        db = get_db()
        sql = f"""
            SELECT p.*, pc.name as category_name 
            FROM {cls.table} p 
            LEFT JOIN product_category pc ON p.category_id = pc.id
            WHERE 1=1
        """
        params = []
        if published_only:
            sql += " AND p.is_published = 1"
        if category_id:
            sql += " AND p.category_id = ?"
            params.append(category_id)
        if featured_only:
            sql += " AND p.is_featured = 1"
        sql += " ORDER BY p.sort_order ASC, p.created DESC"
        if limit:
            sql += f" LIMIT {limit}"
        return db.execute(sql, params).fetchall()
    
    @classmethod
    def get_by_id(cls, id, published_only=True):
        """根据ID获取产品"""
        db = get_db()
        sql = f"""
            SELECT p.*, pc.name as category_name 
            FROM {cls.table} p 
            LEFT JOIN product_category pc ON p.category_id = pc.id
            WHERE p.id = ?
        """
        if published_only:
            sql += " AND p.is_published = 1"
        return db.execute(sql, (id,)).fetchone()


class Service(Model):
    """服务模型"""
    table = "service"
    
    @classmethod
    def get_list(cls, limit=None, published_only=True):
        """获取服务列表"""
        db = get_db()
        sql = f"SELECT * FROM {cls.table} WHERE 1=1"
        if published_only:
            sql += " AND is_published = 1"
        sql += " ORDER BY sort_order ASC"
        if limit:
            sql += f" LIMIT {limit}"
        return db.execute(sql).fetchall()


class Message(Model):
    """留言模型"""
    table = "message"
    
    @classmethod
    def create(cls, data):
        """创建留言"""
        db = get_db()
        db.execute(
            f"""INSERT INTO {cls.table} (name, phone, email, company, content) 
                VALUES (?, ?, ?, ?, ?)""",
            (data.get("name"), data.get("phone"), data.get("email"), 
             data.get("company"), data.get("content"))
        )
        db.commit()
    
    @classmethod
    def mark_as_read(cls, id):
        """标记为已读"""
        db = get_db()
        db.execute(f"UPDATE {cls.table} SET is_read = 1 WHERE id = ?", (id,))
        db.commit()
    
    @classmethod
    def reply(cls, id, reply_content):
        """回复留言"""
        db = get_db()
        db.execute(
            f"UPDATE {cls.table} SET reply = ?, is_read = 1, replied_at = CURRENT_TIMESTAMP WHERE id = ?",
            (reply_content, id)
        )
        db.commit()


class Banner(Model):
    """轮播图模型"""
    table = "banner"
    
    @classmethod
    def get_list(cls, published_only=True):
        """获取轮播图列表"""
        db = get_db()
        sql = f"SELECT * FROM {cls.table} WHERE 1=1"
        if published_only:
            sql += " AND is_published = 1"
        sql += " ORDER BY sort_order ASC"
        return db.execute(sql).fetchall()


class Page(Model):
    """单页面模型"""
    table = "page"
    
    @classmethod
    def get_by_slug(cls, slug, published_only=True):
        """根据slug获取页面"""
        db = get_db()
        sql = f"SELECT * FROM {cls.table} WHERE slug = ?"
        if published_only:
            sql += " AND is_published = 1"
        return db.execute(sql, (slug,)).fetchone()

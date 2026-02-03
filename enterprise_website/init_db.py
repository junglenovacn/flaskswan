"""
数据库初始化脚本
用于创建数据库并设置默认管理员密码
"""
import os

from werkzeug.security import generate_password_hash

# 设置环境变量
os.environ['FLASK_APP'] = 'run.py'

from enterprise_website import create_app
from enterprise_website.db import get_db, init_db


def init_database():
    """初始化数据库"""
    app = create_app()
    
    with app.app_context():
        # 初始化数据库表
        init_db()
        print("数据库表创建完成")
        
        # 设置默认管理员密码
        db = get_db()
        hashed_password = generate_password_hash('admin123')
        
        db.execute(
            "UPDATE admin SET password = ? WHERE username = ?",
            (hashed_password, 'admin')
        )
        db.commit()
        print("管理员密码设置完成")
        print("默认账号: admin")
        print("默认密码: admin123")


if __name__ == '__main__':
    init_database()

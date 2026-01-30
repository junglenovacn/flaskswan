import os
import sys

# 添加项目路径到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from company_website import create_app
from company_website.db import init_db
from werkzeug.security import generate_password_hash

def init_database():
    """初始化数据库并创建管理员账户"""
    app = create_app()
    
    with app.app_context():
        # 初始化数据库表
        init_db()
        
        # 创建管理员账户
        from company_website.db import get_db
        db = get_db()
        
        # 删除现有管理员账户（如果存在）
        db.execute('DELETE FROM admin WHERE username = ?', ('admin',))
        db.commit()
        
        # 创建管理员账户
        password_hash = generate_password_hash('admin123')
        db.execute(
            'INSERT INTO admin (username, password) VALUES (?, ?)',
            ('admin', password_hash)
        )
        db.commit()
        print("管理员账户创建成功！用户名: admin, 密码: admin123")
        
        print("数据库初始化完成！")

if __name__ == '__main__':
    init_database()
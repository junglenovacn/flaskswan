#!/usr/bin/env python
import sys
import os

# 添加项目根目录到Python路径
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_dir)
sys.path.insert(0, os.path.join(base_dir, 'src'))

from werkzeug.security import generate_password_hash
from enterprise import create_app
from enterprise.db import init_db, get_db

app = create_app()

with app.app_context():
    # 重新初始化数据库
    init_db()
    
    # 设置管理员密码
    db = get_db()
    hashed_password = generate_password_hash('admin')
    db.execute("UPDATE user SET password = ? WHERE username = 'admin'", (hashed_password,))
    db.commit()
    
    print("数据库重新初始化成功！")
    print("管理员账号：admin")
    print("管理员密码：admin")

#!/usr/bin/env python
import sys
import os

# 添加项目根目录到Python路径
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_dir)

# 添加src目录到Python路径以使用本地Flask
sys.path.insert(0, os.path.join(base_dir, 'src'))

# 验证werkzeug
try:
    import werkzeug
    print(f"werkzeug 已导入: {werkzeug}")
except ImportError as e:
    print(f"werkzeug 导入失败: {e}")
    sys.exit(1)

from enterprise import create_app
from enterprise.db import init_db

app = create_app()

with app.app_context():
    init_db()
    print("\n数据库初始化成功！")
    print("默认管理员账号：admin")
    print("默认密码：admin")

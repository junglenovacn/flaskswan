#!/usr/bin/env python
import sys
import os

# 添加项目根目录到Python路径
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_dir)
sys.path.insert(0, os.path.join(base_dir, 'src'))

from enterprise import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 50)
    print("企业网站系统已启动！")
    print("=" * 50)
    print("前台访问: http://localhost:5000")
    print("后台管理: http://localhost:5000/admin")
    print("管理员账号: admin")
    print("管理员密码: admin")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)

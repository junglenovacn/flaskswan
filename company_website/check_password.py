import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from company_website import create_app
from werkzeug.security import check_password_hash

app = create_app()

with app.app_context():
    from company_website.db import get_db
    db = get_db()
    
    # 获取管理员账户
    admin = db.execute('SELECT * FROM admin WHERE username = ?', ('admin',)).fetchone()
    
    if admin:
        print("管理员账户存在")
        print(f"用户名: {admin['username']}")
        print(f"密码哈希: {admin['password']}")
        
        # 测试密码
        test_password = 'admin123'
        is_valid = check_password_hash(admin['password'], test_password)
        print(f"密码 '{test_password}' 验证结果: {is_valid}")
    else:
        print("管理员账户不存在")
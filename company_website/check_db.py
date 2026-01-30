import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from company_website import create_app

app = create_app()

with app.app_context():
    from company_website.db import get_db
    db = get_db()
    
    # 检查管理员账户
    admin = db.execute('SELECT * FROM admin').fetchone()
    print("管理员账户ID:", admin['id'] if admin else "无")
    print("管理员用户名:", admin['username'] if admin else "无")
    
    # 检查公司信息
    company_info = db.execute('SELECT * FROM company_info').fetchone()
    print("公司名称:", company_info['name'] if company_info else "无")
    
    # 检查产品数量
    product_count = db.execute('SELECT COUNT(*) FROM product').fetchone()[0]
    print("产品数量:", product_count)
    
    # 检查新闻数量
    news_count = db.execute('SELECT COUNT(*) FROM news').fetchone()[0]
    print("新闻数量:", news_count)
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from company_website import create_app
from company_website.db import get_db

app = create_app()

with app.app_context():
    db = get_db()
    
    # 添加测试数据
    # 公司信息
    db.execute(
        'INSERT INTO company_info (name, description, address, phone, email) VALUES (?, ?, ?, ?, ?)',
        ('示例科技有限公司', '我们是一家专注于创新技术的公司，提供高质量的产品和服务。', '北京市朝阳区科技园区123号', '010-12345678', 'info@example.com')
    )
    
    # 产品
    db.execute(
        'INSERT INTO product (name, description, image) VALUES (?, ?, ?)',
        ('产品A', '这是我们的一款创新产品，具有高性能和可靠性。', '/static/images/product_a.jpg')
    )
    db.execute(
        'INSERT INTO product (name, description, image) VALUES (?, ?, ?)',
        ('产品B', '这是我们的一款经济实惠的产品，适合中小企业使用。', '/static/images/product_b.jpg')
    )
    
    # 新闻
    db.execute(
        'INSERT INTO news (title, content) VALUES (?, ?)',
        ('公司获得重要奖项', '我们的公司在最近的技术创新大赛中获得了一等奖，这是对我们团队努力的认可。')
    )
    db.execute(
        'INSERT INTO news (title, content) VALUES (?, ?)',
        ('新产品发布', '我们很高兴地宣布，我们的新产品已经正式发布，并开始接受预订。')
    )
    
    # 留言
    db.execute(
        'INSERT INTO message (name, email, phone, content) VALUES (?, ?, ?, ?)',
        ('张三', 'zhangsan@example.com', '13800138000', '我对你们的产品很感兴趣，希望能了解更多信息。')
    )
    
    db.commit()
    print("测试数据添加完成！")
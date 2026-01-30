import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from company_website import create_app
import json

app = create_app()

def test_frontend():
    """测试前端页面"""
    print("=== 测试前端页面 ===")
    
    with app.test_client() as client:
        # 测试首页
        response = client.get('/')
        print(f"首页状态码: {response.status_code}")
        
        # 测试关于我们页面
        response = client.get('/about')
        print(f"关于我们页面状态码: {response.status_code}")
        
        # 测试产品页面
        response = client.get('/products')
        print(f"产品页面状态码: {response.status_code}")
        
        # 测试新闻页面
        response = client.get('/news')
        print(f"新闻页面状态码: {response.status_code}")
        
        # 测试联系我们页面
        response = client.get('/contact')
        print(f"联系我们页面状态码: {response.status_code}")
        
        # 测试产品详情页面
        response = client.get('/product/1')
        print(f"产品详情页面状态码: {response.status_code}")
        
        # 测试新闻详情页面
        response = client.get('/news/1')
        print(f"新闻详情页面状态码: {response.status_code}")
        
        # 测试留言提交
        response = client.post('/contact', data={
            'name': '测试用户',
            'email': 'test@example.com',
            'phone': '13800138000',
            'content': '这是一条测试留言。'
        })
        print(f"留言提交状态码: {response.status_code}")

def test_backend():
    """测试后端管理"""
    print("\n=== 测试后端管理 ===")
    
    with app.test_client() as client:
        # 未登录时访问管理后台
        response = client.get('/admin/')
        print(f"未登录访问管理后台状态码: {response.status_code}")
        
        # 登录
        response = client.post('/auth/login', data={
            'username': 'admin',
            'password': 'admin123'
        }, follow_redirects=False)
        print(f"登录状态码: {response.status_code}")
        
        # 登录后访问管理后台
        response = client.get('/admin/')
        print(f"登录后访问管理后台状态码: {response.status_code}")
        
        # 测试公司信息管理
        response = client.get('/admin/company_info')
        print(f"公司信息管理页面状态码: {response.status_code}")
        
        # 测试产品管理
        response = client.get('/admin/products')
        print(f"产品管理页面状态码: {response.status_code}")
        
        # 测试新闻管理
        response = client.get('/admin/news')
        print(f"新闻管理页面状态码: {response.status_code}")
        
        # 测试留言管理
        response = client.get('/admin/messages')
        print(f"留言管理页面状态码: {response.status_code}")
        
        # 测试添加产品
        response = client.post('/admin/product/create', data={
            'name': '测试产品',
            'description': '这是一个测试产品',
            'price': '99.99'
        }, follow_redirects=False)
        print(f"添加产品状态码: {response.status_code}")
        
        # 测试添加新闻
        response = client.post('/admin/news/create', data={
            'title': '测试新闻',
            'content': '这是一条测试新闻'
        }, follow_redirects=False)
        print(f"添加新闻状态码: {response.status_code}")
        
        # 登出
        response = client.get('/auth/logout', follow_redirects=False)
        print(f"登出状态码: {response.status_code}")

if __name__ == '__main__':
    test_frontend()
    test_backend()
    print("\n测试完成！")
import requests
import sys
import os

# 添加项目路径到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from company_website import create_app

# 创建应用实例
app = create_app()

# 测试登录
with app.test_client() as client:
    # 测试访问管理员仪表板（应该重定向到登录页面）
    response = client.get('/admin/')
    print(f"访问 /admin/ 状态码: {response.status_code}")
    
    # 测试登录页面
    response = client.get('/auth/login')
    print(f"GET /auth/login 状态码: {response.status_code}")
    
    # 检查表单是否存在
    content = response.data.decode('utf-8')
    if '<form' in content:
        print("表单存在")
        # 提取表单字段
        import re
        fields = re.findall(r'<input[^>]*name="([^"]*)"[^>]*>', content)
        print(f"表单字段: {fields}")
    else:
        print("表单不存在")
    
    # 测试登录
    response = client.post('/auth/login', data={
        'username': 'admin',
        'password': 'admin123'
    }, follow_redirects=False)  # 不跟随重定向
    print(f"POST /auth/login 状态码: {response.status_code}")
    print(f"重定向位置: {response.location}")
    
    # 检查登录页面的内容，看是否有错误信息
    response = client.get('/auth/login')
    print(f"GET /auth/login 状态码: {response.status_code}")
    content = response.data.decode('utf-8')
    if 'alert' in content:
        print("发现错误信息:")
        # 提取错误信息
        import re
        errors = re.findall(r'<div class="alert[^>]*>(.*?)</div>', content, re.DOTALL)
        for error in errors:
            print(f"- {error.strip()}")
    
    # 检查session
    with client.session_transaction() as sess:
        print(f"Session中的admin_id: {sess.get('admin_id')}")
    
    # 测试登录后访问管理员仪表板
    response = client.get('/admin/')
    print(f"登录后访问 /admin/ 状态码: {response.status_code}")
    print(f"重定向位置: {response.location}")
    
    # 测试访问首页
    response = client.get('/')
    print(f"访问 / 状态码: {response.status_code}")
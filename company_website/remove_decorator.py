import os

# 读取文件内容
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 删除所有@admin_login_required装饰器
content = content.replace('@admin_login_required\n', '')

# 写回文件
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("删除装饰器完成")
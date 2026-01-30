import os

# 读取文件内容
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 替换所有@login_required为@admin_login_required
content = content.replace('@login_required', '@admin_login_required')

# 写回文件
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("替换完成")
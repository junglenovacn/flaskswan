import os
import re

# 模板目录
template_dir = 'd:/pingce/swan0129/glm/flaskswan/company_website/templates'

# 遍历所有模板文件
for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 替换url_for('admin.为url_for('admin_panel.
            new_content = re.sub(r"url_for\('admin\.", "url_for('admin_panel.", content)
            
            # 如果内容有变化，写回文件
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print(f"已更新文件: {file_path}")

print("模板文件更新完成")
import re

# 读取文件内容
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义需要添加登录检查的函数
functions = [
    ('def product_edit(id):', 'def product_edit(id):\n    """编辑产品"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def product_delete(id):', 'def product_delete(id):\n    """删除产品"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def news():', 'def news():\n    """新闻管理列表"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def news_create():', 'def news_create():\n    """创建新闻"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def news_edit(id):', 'def news_edit(id):\n    """编辑新闻"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def news_delete(id):', 'def news_delete(id):\n    """删除新闻"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def messages():', 'def messages():\n    """留言管理"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def message_read(id):', 'def message_read(id):\n    """标记留言为已读"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '),
    ('def message_delete(id):', 'def message_delete(id):\n    """删除留言"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    ')
]

# 为每个函数添加登录检查
for old_func, new_func in functions:
    content = content.replace(old_func, new_func)

# 写回文件
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("为所有函数添加登录检查完成")
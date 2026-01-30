import os

# 读取文件内容
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 在每个函数定义后添加登录检查
functions = [
    'def dashboard():',
    'def company_info():',
    'def products():',
    'def product_create():',
    'def product_edit(id):',
    'def product_delete(id):',
    'def news():',
    'def news_create():',
    'def news_edit(id):',
    'def news_delete(id):',
    'def messages():',
    'def message_read(id):',
    'def message_delete(id):'
]

for func in functions:
    # 找到函数定义并添加登录检查
    old_str = f'@bp.route(\'{func.split(\'(\')[0].split(\' \')[1]}\')\n{func}'
    new_str = f'@bp.route(\'{func.split(\'(\')[0].split(\' \')[1]}\')\n{func}\n    """检查管理员登录状态"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '
    
    # 处理带参数的路由
    if '<int:id>' in content:
        old_str = f'@bp.route(\'{func.split(\'(\')[0].split(\' \')[1].replace(\'edit\', \'<int:id>/edit\').replace(\'delete\', \'<int:id>/delete\').replace(\'read\', \'<int:id>/read\')}\')\n{func}'
        new_str = f'@bp.route(\'{func.split(\'(\')[0].split(\' \')[1].replace(\'edit\', \'<int:id>/edit\').replace(\'delete\', \'<int:id>/delete\').replace(\'read\', \'<int:id>/read\')}\')\n{func}\n    """检查管理员登录状态"""\n    if g.admin is None:\n        return redirect(url_for(\'auth.login\'))\n    '

# 写回文件
with open('d:/pingce/swan0129/glm/flaskswan/company_website/admin.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("添加登录检查完成")
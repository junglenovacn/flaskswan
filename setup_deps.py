#!/usr/bin/env python
import subprocess
import sys
import os

# 使用pip安装依赖到用户目录
deps = ['werkzeug', 'jinja2', 'click', 'itsdangerous', 'markupsafe', 'blinker', 'colorama']

print("正在安装依赖...")
for dep in deps:
    print(f"\n安装 {dep}...")
    result = subprocess.run(
        [sys.executable, '-m', 'pip', 'install', dep, '--user', '--upgrade'],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print(f"✓ {dep} 安装成功")
    else:
        print(f"✗ {dep} 安装失败: {result.stderr}")

print("\n安装完成！")
print("请重新运行 init_db.py")

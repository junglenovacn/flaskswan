#!/usr/bin/env python
import subprocess
import sys

# 安装依赖到site-packages
deps = ['werkzeug', 'jinja2', 'click', 'itsdangerous', 'markupsafe', 'blinker']

for dep in deps:
    try:
        __import__(dep)
        print(f"{dep} 已安装")
    except ImportError:
        print(f"正在安装 {dep}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep, '--target', r'D:\Programs\Python\Python311\Lib\site-packages'])
        print(f"{dep} 安装完成")

print("所有依赖安装完成！")

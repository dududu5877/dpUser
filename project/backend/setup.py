#!/usr/bin/env python
"""
分段胎位调度算法后端设置脚本
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(command, description):
    """运行命令并显示结果"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description}成功")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description}失败")
        print(f"错误信息: {e.stderr}")
        return False


def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python版本过低，需要Python 3.8或更高版本")
        return False
    print(f"✓ Python版本: {version.major}.{version.minor}.{version.micro}")
    return True


def install_dependencies():
    """安装依赖包"""
    return run_command("pip install -r requirements.txt", "安装Python依赖包")


def create_directories():
    """创建必要的目录"""
    directories = [
        'media',
        'media/uploads',
        'media/scheduling_results',
        'static'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ 创建目录: {directory}")


def setup_database():
    """设置数据库"""
    print("\n数据库设置:")
    print("请确保MySQL服务已启动，并创建数据库:")
    print("CREATE DATABASE segment_scheduling_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    
    # 运行数据库迁移
    if not run_command("python manage.py makemigrations", "创建数据库迁移"):
        return False
    
    if not run_command("python manage.py migrate", "执行数据库迁移"):
        return False
    
    return True


def create_superuser():
    """创建超级用户"""
    print("\n创建超级用户:")
    print("请按照提示输入用户名、邮箱和密码")
    return run_command("python manage.py createsuperuser", "创建超级用户")


def main():
    """主函数"""
    print("=" * 50)
    print("分段胎位调度算法后端设置")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        sys.exit(1)
    
    # 安装依赖
    if not install_dependencies():
        print("依赖安装失败，请检查网络连接和pip配置")
        sys.exit(1)
    
    # 创建目录
    create_directories()
    
    # 设置数据库
    if not setup_database():
        print("数据库设置失败，请检查MySQL配置")
        sys.exit(1)
    
    # 创建超级用户
    create_superuser()
    
    print("\n" + "=" * 50)
    print("设置完成！")
    print("=" * 50)
    print("\n启动服务器:")
    print("python manage.py runserver")
    print("\n访问管理后台:")
    print("http://localhost:8000/admin/")
    print("\nAPI接口:")
    print("http://localhost:8000/api/")


if __name__ == "__main__":
    main() 
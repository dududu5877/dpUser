#!/usr/bin/env python
"""
测试主算法文件中的Django环境设置
"""

import os
import sys

# 模拟主算法文件的环境
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)

print(f"🔍 当前目录: {current_dir}")
print(f"🔍 项目根目录: {project_root}")

# 添加项目根目录到Python路径
if project_root not in sys.path:
    sys.path.insert(0, project_root)
    print(f"✅ 添加项目根目录到Python路径: {project_root}")

# 添加backend目录到Python路径
backend_path = os.path.join(project_root, 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
    print(f"✅ 添加backend目录到Python路径: {backend_path}")

# 强制使用backend.settings
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
print("✅ 强制设置 backend.settings")

print(f"🔍 Django设置模块: {os.environ.get('DJANGO_SETTINGS_MODULE')}")

# 尝试导入Django
try:
    import django
    django.setup()
    print("✅ Django.setup() 成功")
    
    # 尝试导入模型
    try:
        from backend.app.models import SchedulingResult as SR, UploadedFile as UF
        print("✅ 从 backend.app.models 导入成功")
        print(f"✅ SchedulingResult: {SR}")
        print(f"✅ UploadedFile: {UF}")
    except ImportError:
        try:
            from app.models import SchedulingResult as SR, UploadedFile as UF
            print("✅ 从 app.models 导入成功")
            print(f"✅ SchedulingResult: {SR}")
            print(f"✅ UploadedFile: {UF}")
        except ImportError as e:
            print(f"❌ 无法导入Django模型: {e}")
            sys.exit(1)
    
    print("\n🎉 Django环境设置成功！")
    
except Exception as e:
    print(f"❌ Django设置失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

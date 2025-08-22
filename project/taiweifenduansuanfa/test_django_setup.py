#!/usr/bin/env python
"""
测试Django环境设置
"""

import os
import sys
import django

def test_django_setup():
    """测试Django环境设置"""
    print("🔍 测试Django环境设置...")
    
    try:
        # 获取当前目录和项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        
        print(f"🔍 当前目录: {current_dir}")
        print(f"🔍 项目根目录: {project_root}")
        
        # 检查各种可能的路径
        paths_to_check = [
            os.path.join(project_root, 'backend', 'backend', 'settings.py'),
            os.path.join(project_root, 'backend', 'settings.py'),
            os.path.join(current_dir, 'backend', 'backend', 'settings.py'),
            os.path.join(current_dir, 'backend', 'settings.py'),
        ]
        
        for i, path in enumerate(paths_to_check):
            exists = os.path.exists(path)
            print(f"🔍 路径{i+1}: {path} - 存在: {exists}")
        
        # 添加项目根目录到Python路径
        if project_root not in sys.path:
            sys.path.insert(0, project_root)
            print(f"✅ 添加项目根目录到Python路径: {project_root}")
        
        # 添加backend目录到Python路径
        backend_path = os.path.join(project_root, 'backend')
        if backend_path not in sys.path:
            sys.path.insert(0, backend_path)
            print(f"✅ 添加backend目录到Python路径: {backend_path}")
        
        print(f"🔍 Python路径: {sys.path[:3]}...")
        
        # 强制使用backend.settings
        os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
        print("✅ 强制设置 backend.settings")
        
        print(f"🔍 Django设置模块: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
        
        # 尝试设置Django
        django.setup()
        print("✅ Django.setup() 成功")
        
        # 尝试导入模型
        try:
            from backend.app.models import SchedulingResult as SR, UploadedFile as UF
            print("✅ 从 backend.app.models 导入成功")
            return True
        except ImportError:
            try:
                from app.models import SchedulingResult as SR, UploadedFile as UF
                print("✅ 从 app.models 导入成功")
                return True
            except ImportError as e:
                print(f"❌ 无法导入Django模型: {e}")
                return False
                
    except Exception as e:
        print(f"❌ Django设置失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_django_setup()
    if success:
        print("\n🎉 Django环境设置成功！")
    else:
        print("\n❌ Django环境设置失败！")

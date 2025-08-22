#!/usr/bin/env python
"""
测试调度详情服务模块的导入
"""

import os
import sys
import django

# 模拟主算法文件的环境设置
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

try:
    # 设置Django
    django.setup()
    print("✅ Django.setup() 成功")
    
    # 测试导入调度详情服务
    print("\n🔍 测试导入调度详情服务...")
    
    try:
        from backend.app.services.scheduling_detail_service import save_display_results_to_database
        print("✅ 从 backend.app.services.scheduling_detail_service 导入成功")
        print(f"✅ save_display_results_to_database: {save_display_results_to_database}")
    except ImportError as e:
        print(f"❌ 从 backend.app.services.scheduling_detail_service 导入失败: {e}")
        
        # 尝试其他导入路径
        try:
            from app.services.scheduling_detail_service import save_display_results_to_database
            print("✅ 从 app.services.scheduling_detail_service 导入成功")
            print(f"✅ save_display_results_to_database: {save_display_results_to_database}")
        except ImportError as e2:
            print(f"❌ 从 app.services.scheduling_detail_service 导入也失败: {e2}")
            
            # 尝试直接导入模块
            try:
                import backend.app.services.scheduling_detail_service as service_module
                save_display_results_to_database = service_module.save_display_results_to_database
                print("✅ 直接导入 backend.app.services.scheduling_detail_service 成功")
                print(f"✅ save_display_results_to_database: {save_display_results_to_database}")
            except ImportError as e3:
                print(f"❌ 直接导入也失败: {e3}")
                sys.exit(1)
    
    print("\n🎉 调度详情服务导入成功！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

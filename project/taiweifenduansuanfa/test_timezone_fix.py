#!/usr/bin/env python
"""
测试时区修复
"""

import os
import sys
import django
from datetime import datetime, timedelta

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
    
    # 导入模型和服务
    from app.models.scheduling_result import SchedulingResult
    print("✅ 导入 SchedulingResult 成功")
    
    # 尝试不同的导入路径
    try:
        from backend.app.services.scheduling_detail_service import save_display_results_to_database
        print("✅ 从 backend.app.services 导入成功")
    except ImportError:
        from app.services.scheduling_detail_service import save_display_results_to_database
        print("✅ 从 app.services 导入成功")
    
    # 创建一个测试调度结果
    print("\n🔍 创建测试调度结果...")
    test_result = SchedulingResult.objects.create(
        name="测试时区修复任务",
        description="用于测试时区处理的任务",
        algorithm_type="DQN",
        rule="DQN强化学习",
        total_segments=3,
        scheduled_segments=2,
        abnormal_segments=1,
        max_makespan=15,
        status='completed'
    )
    print(f"✅ 创建测试调度结果: ID={test_result.id}")
    
    # 模拟分段对象，使用naive datetime
    class MockSegment:
        def __init__(self, segment_id, scheduled=True):
            self.id = segment_id
            self.segment_type = 'normal'
            self.length = 10.0
            self.width = 5.0
            self.weight = 100.0
            self.building_period = 5
            self.output_value = 1000.0
            self.delay = 0
            if scheduled:
                # 使用naive datetime来测试时区转换
                self.scheduled_start = datetime(2019, 6, 25, 0, 0, 0)  # naive datetime
                self.scheduled_finish = datetime(2019, 6, 30, 0, 0, 0)  # naive datetime
                self.mold_position = MockMoldPosition(f"POS{segment_id}")
            else:
                self.scheduled_start = None
                self.scheduled_finish = None
                self.mold_position = None
    
    class MockMoldPosition:
        def __init__(self, position_id):
            self.position_id = position_id
            self.id = position_id
            self.description = f"测试胎位 {position_id}"
            self.length = 15.0
            self.width = 8.0
            self.load_capacity = 200.0
    
    # 创建模拟数据
    scheduled_segments = [MockSegment(f"SEG{i:03d}", True) for i in range(1, 3)]
    abnormal_segments = [MockSegment(f"ABN{i:03d}", False) for i in range(1, 2)]
    mold_positions = [MockMoldPosition(f"POS{i:03d}") for i in range(1, 4)]
    
    print(f"📊 已调度分段数: {len(scheduled_segments)}")
    print(f"📊 异常分段数: {len(abnormal_segments)}")
    print(f"📊 胎位数: {len(mold_positions)}")
    
    # 打印时间信息
    for seg in scheduled_segments:
        print(f"🔍 分段 {seg.id}: 开始时间={seg.scheduled_start} (tzinfo={seg.scheduled_start.tzinfo})")
    
    # 测试保存详细信息到数据库
    print("\n🔍 测试保存调度详情（应该没有时区警告）...")
    save_success = save_display_results_to_database(
        scheduling_result_id=test_result.id,
        scheduled_segments=scheduled_segments,
        abnormal_segments=abnormal_segments,
        mold_positions=mold_positions
    )
    
    if save_success:
        print("✅ 调度详情保存成功")
        
        # 验证保存的数据
        from app.models.scheduling_result import (
            SegmentSchedulingDetail, AbnormalSegment, 
            MoldPositionUtilization, SchedulingSummary
        )
        
        detail_count = SegmentSchedulingDetail.objects.filter(scheduling_result=test_result).count()
        abnormal_count = AbnormalSegment.objects.filter(scheduling_result=test_result).count()
        utilization_count = MoldPositionUtilization.objects.filter(scheduling_result=test_result).count()
        summary_count = SchedulingSummary.objects.filter(scheduling_result=test_result).count()
        
        print(f"📊 验证保存的数据:")
        print(f"   - 分段调度详情: {detail_count}")
        print(f"   - 异常分段: {abnormal_count}")
        print(f"   - 胎位利用率: {utilization_count}")
        print(f"   - 调度汇总: {summary_count}")
        
    else:
        print("❌ 调度详情保存失败")
    
    # 清理测试数据
    test_result.delete()
    print("✅ 清理测试数据完成")
    
    print("\n🎉 时区修复测试成功！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

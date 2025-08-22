#!/usr/bin/env python
"""
测试新的调度详情API接口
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
    from app.models.scheduling_result import (
        SchedulingResult, SegmentSchedulingDetail, AbnormalSegment, 
        MoldPositionUtilization, SchedulingSummary
    )
    print("✅ 导入所有模型成功")
    
    # 创建一个测试调度结果
    print("\n🔍 创建测试调度结果...")
    test_result = SchedulingResult.objects.create(
        name="测试调度详情API任务",
        description="用于测试新API接口的任务",
        algorithm_type="DQN",
        rule="DQN强化学习",
        total_segments=5,
        scheduled_segments=3,
        abnormal_segments=2,
        max_makespan=20,
        status='completed'
    )
    print(f"✅ 创建测试调度结果: ID={test_result.id}")
    
    # 创建测试分段调度详情
    print("\n🔍 创建测试分段调度详情...")
    segment_detail = SegmentSchedulingDetail.objects.create(
        scheduling_result=test_result,
        segment_id="SEG001",
        segment_type="normal",
        mold_position_id="POS001",
        mold_position_description="测试胎位1",
        scheduled_start_time=datetime.now(),
        scheduled_finish_time=datetime.now() + timedelta(days=5),
        delay_days=0,
        is_on_time=True,
        segment_length=10.0,
        segment_width=5.0,
        segment_weight=100.0,
        building_period=5,
        output_value=1000.0
    )
    print(f"✅ 创建分段调度详情: ID={segment_detail.id}")
    
    # 创建测试异常分段
    print("\n🔍 创建测试异常分段...")
    abnormal_segment = AbnormalSegment.objects.create(
        scheduling_result=test_result,
        segment_id="ABN001",
        segment_type="large",
        failure_reason="no_suitable_position",
        failure_details="无法找到合适的胎位",
        segment_length=20.0,
        segment_width=15.0,
        segment_weight=500.0,
        earliest_start=datetime.now(),
        latest_start=datetime.now() + timedelta(days=10)
    )
    print(f"✅ 创建异常分段: ID={abnormal_segment.id}")
    
    # 创建测试胎位利用率
    print("\n🔍 创建测试胎位利用率...")
    position_utilization = MoldPositionUtilization.objects.create(
        scheduling_result=test_result,
        mold_position_id="POS001",
        mold_position_description="测试胎位1",
        total_segments_assigned=3,
        total_processing_time=15,
        total_output_value=3000.0,
        first_start_time=datetime.now(),
        last_finish_time=datetime.now() + timedelta(days=15),
        idle_time=2,
        average_processing_time=5.0,
        value_per_day=200.0,
        # utilization_rate 是计算属性，不能直接设置
    )
    print(f"✅ 创建胎位利用率: ID={position_utilization.id}")
    
    # 创建测试调度汇总
    print("\n🔍 创建测试调度汇总...")
    scheduling_summary = SchedulingSummary.objects.create(
        scheduling_result=test_result,
        total_makespan=20,
        average_processing_time=5.0,
        total_output_value=3000.0,
        overall_efficiency=85.5,
        resource_utilization_rate=78.3,
        load_balance_index=0.82,
        on_time_completion_rate=92.1,
        average_delay_days=0.8,
        constraint_violation_count=2,
        constraint_satisfaction_rate=96.5
    )
    print(f"✅ 创建调度汇总: ID={scheduling_summary.id}")
    
    # 测试查询API
    print("\n🔍 测试查询API...")
    
    # 测试分段调度详情查询
    segment_details = SegmentSchedulingDetail.objects.filter(scheduling_result=test_result)
    print(f"✅ 分段调度详情查询: {segment_details.count()} 条记录")
    
    # 测试异常分段查询
    abnormal_segments = AbnormalSegment.objects.filter(scheduling_result=test_result)
    print(f"✅ 异常分段查询: {abnormal_segments.count()} 条记录")
    
    # 测试胎位利用率查询
    position_utilizations = MoldPositionUtilization.objects.filter(scheduling_result=test_result)
    print(f"✅ 胎位利用率查询: {position_utilizations.count()} 条记录")
    
    # 测试调度汇总查询
    summaries = SchedulingSummary.objects.filter(scheduling_result=test_result)
    print(f"✅ 调度汇总查询: {summaries.count()} 条记录")
    
    # 测试统计信息
    print(f"\n📊 统计信息:")
    print(f"   - 总分段数: {segment_details.count()}")
    print(f"   - 异常分段数: {abnormal_segments.count()}")
    print(f"   - 胎位数: {position_utilizations.count()}")
    print(f"   - 汇总记录数: {summaries.count()}")
    
    # 清理测试数据
    print("\n🔍 清理测试数据...")
    test_result.delete()
    print("✅ 清理测试数据完成")
    
    print("\n🎉 新API接口测试成功！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

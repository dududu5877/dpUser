#!/usr/bin/env python
"""
测试数据库连接和调度详情模型
"""

import os
import sys
import django
from datetime import datetime, timedelta

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from app.models.scheduling_result import (
    SchedulingResult, SegmentSchedulingDetail, AbnormalSegment,
    MoldPositionUtilization, SchedulingSummary
)

def test_database_connection():
    """测试数据库连接"""
    print("🔍 测试数据库连接...")
    
    try:
        # 测试基本查询
        result_count = SchedulingResult.objects.count()
        print(f"✅ 数据库连接成功，现有调度结果数: {result_count}")
        
        # 测试新模型
        detail_count = SegmentSchedulingDetail.objects.count()
        abnormal_count = AbnormalSegment.objects.count()
        utilization_count = MoldPositionUtilization.objects.count()
        summary_count = SchedulingSummary.objects.count()
        
        print(f"📊 现有数据统计:")
        print(f"   - 分段调度详情: {detail_count}")
        print(f"   - 异常分段: {abnormal_count}")
        print(f"   - 胎位利用率: {utilization_count}")
        print(f"   - 调度汇总: {summary_count}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_model_creation():
    """测试模型创建"""
    print("\n🔍 测试模型创建...")
    
    try:
        # 创建一个测试调度结果
        test_result = SchedulingResult.objects.create(
            name="测试调度任务",
            description="用于测试的调度任务",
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
        test_detail = SegmentSchedulingDetail.objects.create(
            scheduling_result=test_result,
            segment_id="TEST001",
            segment_type="normal",
            mold_position_id="POS001",
            mold_position_description="测试胎位",
            scheduled_start_time=datetime.now(),
            scheduled_finish_time=datetime.now() + timedelta(days=5),
            delay_days=0,
            is_on_time=True,
            building_period=5,
            output_value=1000.0
        )
        print(f"✅ 创建测试分段详情: ID={test_detail.id}")
        
        # 创建测试异常分段
        test_abnormal = AbnormalSegment.objects.create(
            scheduling_result=test_result,
            segment_id="ABNORMAL001",
            segment_type="normal",
            failure_reason="no_suitable_position",
            failure_details="无法找到合适的胎位"
        )
        print(f"✅ 创建测试异常分段: ID={test_abnormal.id}")
        
        # 创建测试胎位利用率
        test_utilization = MoldPositionUtilization.objects.create(
            scheduling_result=test_result,
            mold_position_id="POS001",
            mold_position_description="测试胎位",
            total_segments_assigned=3,
            total_processing_time=15,
            total_output_value=3000.0,
            first_start_time=datetime.now(),
            last_finish_time=datetime.now() + timedelta(days=15)
        )
        print(f"✅ 创建测试胎位利用率: ID={test_utilization.id}")
        
        # 创建测试调度汇总
        test_summary = SchedulingSummary.objects.create(
            scheduling_result=test_result,
            total_makespan=20,
            average_processing_time=5.0,
            total_output_value=3000.0,
            overall_efficiency=85.0,
            resource_utilization_rate=90.0,
            load_balance_index=0.8,
            on_time_completion_rate=80.0,
            average_delay_days=1.0,
            constraint_violation_count=2,
            constraint_satisfaction_rate=60.0
        )
        print(f"✅ 创建测试调度汇总: ID={test_summary.id}")
        
        # 验证数据
        print(f"\n📊 验证创建的数据:")
        print(f"   - 分段调度详情: {SegmentSchedulingDetail.objects.filter(scheduling_result=test_result).count()}")
        print(f"   - 异常分段: {AbnormalSegment.objects.filter(scheduling_result=test_result).count()}")
        print(f"   - 胎位利用率: {MoldPositionUtilization.objects.filter(scheduling_result=test_result).count()}")
        print(f"   - 调度汇总: {SchedulingSummary.objects.filter(scheduling_result=test_result).count()}")
        
        # 清理测试数据
        test_result.delete()
        print(f"✅ 清理测试数据完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 模型创建测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试数据库连接和模型...")
    
    # 测试数据库连接
    if not test_database_connection():
        print("❌ 数据库连接测试失败，退出")
        return
    
    # 测试模型创建
    if not test_model_creation():
        print("❌ 模型创建测试失败")
        return
    
    print("\n🎉 所有测试通过！数据库和模型工作正常。")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
测试DQN算法与Django数据库的集成
"""

import os
import sys
import django
from datetime import datetime

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.backend.settings')
django.setup()

from backend.app.models import SchedulingResult, UploadedFile
from django.core.management import call_command


def test_dqn_integration():
    """测试DQN算法集成"""
    print("开始测试DQN算法与Django数据库的集成...")
    
    # 1. 检查数据库连接
    try:
        # 检查是否有上传的文件记录
        mold_files = UploadedFile.objects.filter(file_type='mold').count()
        segment_files = UploadedFile.objects.filter(file_type='segment').count()
        
        print(f"数据库连接正常")
        print(f"胎位文件记录数: {mold_files}")
        print(f"分段文件记录数: {segment_files}")
        
    except Exception as e:
        print(f"数据库连接失败: {e}")
        return False
    
    # 2. 运行DQN算法（使用较少的训练轮次进行测试）
    try:
        print("\n开始运行DQN算法...")
        call_command(
            'run_dqn_scheduling',
            episodes=1,  # 只运行1个episode进行测试
            batch_size=64,
            seed=42,
            save_interval=1
        )
        print("DQN算法运行完成")
        
    except Exception as e:
        print(f"DQN算法运行失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 3. 检查调度结果是否保存到数据库
    try:
        # 查找最新的DQN调度结果
        latest_result = SchedulingResult.objects.filter(
            algorithm_type='DQN'
        ).order_by('-created_at').first()
        
        if latest_result:
            print(f"\n调度结果已保存到数据库:")
            print(f"ID: {latest_result.id}")
            print(f"任务名称: {latest_result.name}")
            print(f"算法类型: {latest_result.algorithm_type}")
            print(f"状态: {latest_result.status}")
            print(f"总分段数: {latest_result.total_segments}")
            print(f"已调度分段数: {latest_result.scheduled_segments}")
            print(f"异常分段数: {latest_result.abnormal_segments}")
            print(f"最大完工时间: {latest_result.max_makespan} 天")
            print(f"创建时间: {latest_result.created_at}")
            
            return True
        else:
            print("未找到DQN调度结果")
            return False
            
    except Exception as e:
        print(f"查询调度结果失败: {e}")
        return False


def test_api_endpoint():
    """测试API端点"""
    print("\n测试API端点...")
    
    try:
        from django.test import Client
        from django.urls import reverse
        import json
        
        client = Client()
        
        # 测试DQN API端点
        response = client.post('/api/dqn/', {
            'episodes': 1,
            'batch_size': 64,
            'seed': 42,
            'save_interval': 1
        }, content_type='application/json')
        
        if response.status_code == 200:
            data = response.json()
            print("API端点测试成功")
            print(f"响应: {data}")
            return True
        else:
            print(f"API端点测试失败，状态码: {response.status_code}")
            print(f"响应: {response.content}")
            return False
            
    except Exception as e:
        print(f"API端点测试失败: {e}")
        return False


def main():
    """主函数"""
    print("=" * 50)
    print("DQN算法与Django数据库集成测试")
    print("=" * 50)
    
    # 测试1: 直接运行DQN算法
    print("\n测试1: 直接运行DQN算法")
    test1_result = test_dqn_integration()
    
    # 测试2: 通过API端点运行
    print("\n测试2: 通过API端点运行DQN算法")
    test2_result = test_api_endpoint()
    
    # 总结
    print("\n" + "=" * 50)
    print("测试结果总结:")
    print(f"直接运行DQN算法: {'成功' if test1_result else '失败'}")
    print(f"API端点测试: {'成功' if test2_result else '失败'}")
    
    if test1_result and test2_result:
        print("\n✅ 所有测试通过！DQN算法与Django数据库集成成功。")
    else:
        print("\n❌ 部分测试失败，请检查错误信息。")
    
    print("=" * 50)


if __name__ == "__main__":
    main() 
#!/usr/bin/env python3
"""
DQN算法与Django数据库集成使用示例
"""

import os
import sys
import django
import requests
import json
from datetime import datetime

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.backend.settings')
django.setup()

from backend.app.models import SchedulingResult
from django.core.management import call_command
from django.db import models


def example_1_django_command():
    """示例1: 使用Django管理命令运行DQN算法"""
    print("=" * 50)
    print("示例1: 使用Django管理命令运行DQN算法")
    print("=" * 50)
    
    try:
        # 运行DQN算法（使用较少的训练轮次进行演示）
        call_command(
            'run_dqn_scheduling',
            episodes=2,      # 只训练2个episode
            batch_size=64,   # 较小的批次大小
            seed=42,         # 固定随机种子
            save_interval=1  # 每个episode都保存
        )
        
        print("✅ DQN算法运行成功！")
        
        # 查询最新的调度结果
        latest_result = SchedulingResult.objects.filter(
            algorithm_type='DQN'
        ).order_by('-created_at').first()
        
        if latest_result:
            print(f"\n📊 调度结果:")
            print(f"   ID: {latest_result.id}")
            print(f"   任务名称: {latest_result.name}")
            print(f"   总分段数: {latest_result.total_segments}")
            print(f"   已调度分段数: {latest_result.scheduled_segments}")
            print(f"   异常分段数: {latest_result.abnormal_segments}")
            print(f"   最大完工时间: {latest_result.max_makespan} 天")
            print(f"   状态: {latest_result.status}")
        
        return True
        
    except Exception as e:
        print(f"❌ 运行失败: {e}")
        return False


def example_2_api_endpoint():
    """示例2: 使用RESTful API运行DQN算法"""
    print("\n" + "=" * 50)
    print("示例2: 使用RESTful API运行DQN算法")
    print("=" * 50)
    
    try:
        # 启动Django服务器（在另一个终端中运行）
        print("请确保Django服务器正在运行:")
        print("cd backend && python manage.py runserver")
        
        # API请求参数
        api_url = "http://localhost:8000/api/dqn/"
        params = {
            "episodes": 1,       # 只训练1个episode
            "batch_size": 64,    # 较小的批次大小
            "seed": 42,          # 固定随机种子
            "save_interval": 1   # 每个episode都保存
        }
        
        print(f"\n发送API请求到: {api_url}")
        print(f"参数: {json.dumps(params, indent=2)}")
        
        # 发送POST请求
        response = requests.post(
            api_url,
            json=params,
            headers={'Content-Type': 'application/json'},
            timeout=300  # 5分钟超时
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API调用成功！")
            print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"❌ API调用失败，状态码: {response.status_code}")
            print(f"响应: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到Django服务器，请确保服务器正在运行")
        return False
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        return False


def example_3_query_results():
    """示例3: 查询调度结果"""
    print("\n" + "=" * 50)
    print("示例3: 查询调度结果")
    print("=" * 50)
    
    try:
        # 查询所有DQN调度结果
        dqn_results = SchedulingResult.objects.filter(
            algorithm_type='DQN'
        ).order_by('-created_at')
        
        print(f"找到 {dqn_results.count()} 个DQN调度结果:")
        
        for i, result in enumerate(dqn_results[:5]):  # 只显示前5个
            print(f"\n结果 {i+1}:")
            print(f"  ID: {result.id}")
            print(f"  任务名称: {result.name}")
            print(f"  算法类型: {result.algorithm_type}")
            print(f"  状态: {result.status}")
            print(f"  总分段数: {result.total_segments}")
            print(f"  已调度分段数: {result.scheduled_segments}")
            print(f"  异常分段数: {result.abnormal_segments}")
            print(f"  最大完工时间: {result.max_makespan} 天")
            print(f"  创建时间: {result.created_at}")
            
            if result.result_file_path:
                print(f"  结果文件: {result.result_file_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return False


def example_4_download_result():
    """示例4: 下载调度结果文件"""
    print("\n" + "=" * 50)
    print("示例4: 下载调度结果文件")
    print("=" * 50)
    
    try:
        # 获取最新的DQN调度结果
        latest_result = SchedulingResult.objects.filter(
            algorithm_type='DQN'
        ).order_by('-created_at').first()
        
        if not latest_result:
            print("❌ 没有找到DQN调度结果")
            return False
        
        if not latest_result.result_file_path:
            print("❌ 该调度结果没有关联的文件")
            return False
        
        # 构建下载URL
        download_url = f"http://localhost:8000/api/schedule/{latest_result.id}/download/"
        
        print(f"下载URL: {download_url}")
        print("请确保Django服务器正在运行，然后在浏览器中访问上述URL")
        
        # 或者使用requests下载
        try:
            response = requests.get(download_url, timeout=30)
            if response.status_code == 200:
                # 保存文件
                filename = f"downloaded_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"✅ 文件已下载到: {filename}")
                return True
            else:
                print(f"❌ 下载失败，状态码: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("❌ 无法连接到Django服务器")
            return False
            
    except Exception as e:
        print(f"❌ 下载失败: {e}")
        return False


def example_5_statistics():
    """示例5: 查看统计信息"""
    print("\n" + "=" * 50)
    print("示例5: 查看统计信息")
    print("=" * 50)
    
    try:
        # 统计信息
        total_results = SchedulingResult.objects.count()
        dqn_results = SchedulingResult.objects.filter(algorithm_type='DQN').count()
        completed_results = SchedulingResult.objects.filter(status='completed').count()
        failed_results = SchedulingResult.objects.filter(status='failed').count()
        
        print(f"📈 调度结果统计:")
        print(f"  总调度结果数: {total_results}")
        print(f"  DQN算法结果数: {dqn_results}")
        print(f"  已完成结果数: {completed_results}")
        print(f"  失败结果数: {failed_results}")
        
        if dqn_results > 0:
            # DQN算法性能统计
            dqn_completed = SchedulingResult.objects.filter(
                algorithm_type='DQN', 
                status='completed'
            )
            
            if dqn_completed.exists():
                avg_segments = dqn_completed.aggregate(
                    avg_total=models.Avg('total_segments'),
                    avg_scheduled=models.Avg('scheduled_segments'),
                    avg_makespan=models.Avg('max_makespan')
                )
                
                print(f"\n🎯 DQN算法性能统计:")
                print(f"  平均总分段数: {avg_segments['avg_total']:.1f}")
                print(f"  平均已调度分段数: {avg_segments['avg_scheduled']:.1f}")
                print(f"  平均最大完工时间: {avg_segments['avg_makespan']:.1f} 天")
        
        return True
        
    except Exception as e:
        print(f"❌ 统计失败: {e}")
        return False


def main():
    """主函数"""
    print("🚀 DQN算法与Django数据库集成使用示例")
    print("=" * 60)
    
    # 运行所有示例
    examples = [
        ("Django管理命令", example_1_django_command),
        ("RESTful API", example_2_api_endpoint),
        ("查询结果", example_3_query_results),
        ("下载文件", example_4_download_result),
        ("统计信息", example_5_statistics),
    ]
    
    results = []
    
    for name, func in examples:
        print(f"\n正在运行示例: {name}")
        try:
            success = func()
            results.append((name, success))
        except Exception as e:
            print(f"❌ 示例 {name} 运行出错: {e}")
            results.append((name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("📋 示例运行总结:")
    print("=" * 60)
    
    for name, success in results:
        status = "✅ 成功" if success else "❌ 失败"
        print(f"{name}: {status}")
    
    success_count = sum(1 for _, success in results if success)
    total_count = len(results)
    
    print(f"\n总计: {success_count}/{total_count} 个示例运行成功")
    
    if success_count == total_count:
        print("🎉 所有示例都运行成功！DQN算法与Django数据库集成正常工作。")
    else:
        print("⚠️  部分示例运行失败，请检查错误信息并确保环境配置正确。")


if __name__ == "__main__":
    main() 
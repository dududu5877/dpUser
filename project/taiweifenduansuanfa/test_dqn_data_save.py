#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DQN数据保存功能测试脚本
测试批量训练结果、训练结果和最终结果的保存功能
"""

import sys
import os
from datetime import datetime, timedelta
import json

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from mysql_input import MySQLInput

def test_dqn_data_save():
    """测试DQN数据保存功能"""
    
    print("🧪 开始测试DQN数据保存功能...")
    
    # 创建MySQL连接
    mysql_input = MySQLInput()
    if not mysql_input.connect():
        print("❌ 无法连接到MySQL数据库")
        return False
    
    try:
        # 测试数据
        test_seed = 999
        test_segments_count = 100
        test_episodes = 10
        
        # 模拟训练历史数据
        makespan_history = [
            datetime.now() + timedelta(days=i) for i in range(5)
        ]
        reward_history = [0.1 * i for i in range(5)]
        epsilon_history = [0.9 * (0.99 ** i) for i in range(5)]
        std_value_history = [0.5 + 0.1 * i for i in range(5)]
        std_segments_history = [0.3 + 0.05 * i for i in range(5)]
        best_makespan_episode = [1, 2, 3]
        best_std_dev_velue_episode = [2, 3, 4]
        best_monthly_std_segments_episode = [1, 2, 3]
        
        print("📊 测试数据准备完成")
        print(f"  - 种子: {test_seed}")
        print(f"  - 分段数: {test_segments_count}")
        print(f"  - 训练轮次: {test_episodes}")
        print(f"  - 历史数据长度: {len(makespan_history)}")
        
        # 测试1: 保存批量训练结果
        print("\n🧪 测试1: 保存批量训练结果到 dqn_batch_results 表")
        batch_save_success = mysql_input.save_batch_training_results(
            batch_num=1,
            seed=test_seed,
            segments_count=test_segments_count,
            episodes_completed=test_episodes,
            makespan_history=makespan_history,
            reward_history=reward_history,
            epsilon_history=epsilon_history,
            std_value_history=std_value_history,
            std_segments_history=std_segments_history,
            best_makespan_episode=best_makespan_episode,
            best_std_dev_velue_episode=best_std_dev_velue_episode,
            best_monthly_std_segments_episode=best_monthly_std_segments_episode
        )
        
        if batch_save_success:
            print("✅ 批量训练结果保存成功")
        else:
            print("❌ 批量训练结果保存失败")
            return False
        
        # 测试2: 保存训练结果
        print("\n🧪 测试2: 保存训练结果到 dqn_training_summary 和 dqn_training_details 表")
        
        training_data = []
        for i in range(len(makespan_history)):
            training_data.append({
                'episode': i + 1,
                'makespan': makespan_history[i],
                'reward': reward_history[i],
                'epsilon': epsilon_history[i],
                'load_balance': std_value_history[i],
                'std_segments': std_segments_history[i]
            })
        
        training_save_success = mysql_input.save_training_results(
            seed=test_seed,
            segments_count=test_segments_count,
            episodes=test_episodes,
            training_data=training_data
        )
        
        if training_save_success:
            print("✅ 训练结果保存成功")
        else:
            print("❌ 训练结果保存失败")
            return False
        
        # 测试3: 保存最终调度结果
        print("\n🧪 测试3: 保存最终调度结果到 dqn_final_results 表")
        
        final_save_success = mysql_input.save_final_scheduling_result(
            seed=test_seed,
            segments_count=test_segments_count,
            episodes=test_episodes,
            final_makespan=datetime.now(),
            final_reward=0.5,
            final_epsilon=0.01,
            final_std_value=0.6,
            final_monthly_std_segments=0.4
        )
        
        if final_save_success:
            print("✅ 最终调度结果保存成功，ID:", final_save_success)
        else:
            print("❌ 最终调度结果保存失败")
            return False
        
        # 验证数据是否真的保存到了数据库
        print("\n🔍 验证数据是否成功保存到数据库...")
        
        cursor = mysql_input.connection.cursor()
        
        # 检查 dqn_batch_results 表
        cursor.execute("SELECT COUNT(*) FROM dqn_batch_results WHERE seed = %s", (test_seed,))
        batch_count = cursor.fetchone()[0]
        print(f"📊 dqn_batch_results 表中种子 {test_seed} 的记录数: {batch_count}")
        
        # 检查 dqn_training_summary 表
        cursor.execute("SELECT COUNT(*) FROM dqn_training_summary WHERE seed = %s", (test_seed,))
        summary_count = cursor.fetchone()[0]
        print(f"📊 dqn_training_summary 表中种子 {test_seed} 的记录数: {summary_count}")
        
        # 检查 dqn_training_details 表
        cursor.execute("SELECT COUNT(*) FROM dqn_training_details d JOIN dqn_training_summary s ON d.summary_id = s.id WHERE s.seed = %s", (test_seed,))
        details_count = cursor.fetchone()[0]
        print(f"📊 dqn_training_details 表中种子 {test_seed} 的记录数: {details_count}")
        
        # 检查 dqn_final_results 表
        cursor.execute("SELECT COUNT(*) FROM dqn_final_results WHERE seed = %s", (test_seed,))
        final_count = cursor.fetchone()[0]
        print(f"📊 dqn_final_results 表中种子 {test_seed} 的记录数: {final_count}")
        
        cursor.close()
        
        # 总结测试结果
        total_records = batch_count + summary_count + details_count + final_count
        print(f"\n📊 测试总结: 总共保存了 {total_records} 条记录")
        
        if total_records > 0:
            print("✅ DQN数据保存功能测试成功！")
            return True
        else:
            print("❌ DQN数据保存功能测试失败！")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 清理测试数据（可选）
        print("\n🧹 清理测试数据...")
        try:
            cursor = mysql_input.connection.cursor()
            
            # 删除测试数据
            cursor.execute("DELETE FROM dqn_batch_results WHERE seed = %s", (test_seed,))
            cursor.execute("DELETE FROM dqn_training_details d JOIN dqn_training_summary s ON d.summary_id = s.id WHERE s.seed = %s", (test_seed,))
            cursor.execute("DELETE FROM dqn_training_summary WHERE seed = %s", (test_seed,))
            cursor.execute("DELETE FROM dqn_final_results WHERE seed = %s", (test_seed,))
            
            mysql_input.connection.commit()
            print("✅ 测试数据清理完成")
            
            cursor.close()
        except Exception as e:
            print(f"⚠️ 清理测试数据时出错: {e}")
        
        # 关闭数据库连接
        mysql_input.disconnect()

if __name__ == "__main__":
    print("🚀 DQN数据保存功能测试开始")
    
    if test_dqn_data_save():
        print("\n🎉 所有测试通过！DQN数据保存功能正常工作")
    else:
        print("\n💥 测试失败！DQN数据保存功能存在问题")
        sys.exit(1)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DQN数据库表检查和创建脚本
检查并创建DQN训练和结果相关的数据库表
"""

import pymysql
from config import get_database_config
import json

def create_dqn_tables():
    """创建DQN相关的数据库表"""
    
    # 获取数据库配置
    config = get_database_config()
    
    try:
        # 连接数据库
        connection = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset=config['charset'],
            autocommit=False
        )
        
        cursor = connection.cursor()
        print("✅ 数据库连接成功")
        
        # 1. 创建 dqn_batch_results 表
        create_batch_results_table = """
        CREATE TABLE IF NOT EXISTS dqn_batch_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            batch_num INT NOT NULL COMMENT '批次号',
            seed INT NOT NULL COMMENT '随机种子',
            segments_count INT NOT NULL COMMENT '分段数量',
            episodes_completed INT NOT NULL COMMENT '已完成的训练轮次',
            makespan_history JSON COMMENT '完工时间历史',
            reward_history JSON COMMENT '奖励历史',
            epsilon_history JSON COMMENT '探索率历史',
            std_value_history JSON COMMENT '标准差历史',
            std_segments_history JSON COMMENT '分段标准差历史',
            best_makespan_episode JSON COMMENT '最佳完工时间轮次',
            best_std_dev_velue_episode JSON COMMENT '最佳标准差轮次',
            best_monthly_std_segments_episode JSON COMMENT '最佳月度分段标准差轮次',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            INDEX idx_batch_num (batch_num),
            INDEX idx_seed (seed),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN批量训练结果表'
        """
        
        cursor.execute(create_batch_results_table)
        print("✅ dqn_batch_results 表创建成功")
        
        # 2. 创建 dqn_training_summary 表
        create_summary_table = """
        CREATE TABLE IF NOT EXISTS dqn_training_summary (
            id INT AUTO_INCREMENT PRIMARY KEY,
            seed INT NOT NULL COMMENT '随机种子',
            segments_count INT NOT NULL COMMENT '分段数量',
            episodes INT NOT NULL COMMENT '训练轮次',
            total_episodes INT NOT NULL COMMENT '总轮次',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            INDEX idx_seed (seed),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN训练摘要表'
        """
        
        cursor.execute(create_summary_table)
        print("✅ dqn_training_summary 表创建成功")
        
        # 3. 创建 dqn_training_details 表
        create_details_table = """
        CREATE TABLE IF NOT EXISTS dqn_training_details (
            id INT AUTO_INCREMENT PRIMARY KEY,
            summary_id INT NOT NULL COMMENT '摘要ID',
            episode INT NOT NULL COMMENT '训练轮次',
            makespan DATETIME COMMENT '完工时间',
            reward DECIMAL(10,4) COMMENT '奖励值',
            epsilon DECIMAL(10,6) COMMENT '探索率',
            load_balance DECIMAL(10,4) COMMENT '负载均衡指标',
            std_segments DECIMAL(10,4) COMMENT '分段标准差',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            FOREIGN KEY (summary_id) REFERENCES dqn_training_summary(id) ON DELETE CASCADE,
            INDEX idx_summary_id (summary_id),
            INDEX idx_episode (episode)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN训练详细数据表'
        """
        
        cursor.execute(create_details_table)
        print("✅ dqn_training_details 表创建成功")
        
        # 4. 创建 dqn_final_results 表
        create_final_results_table = """
        CREATE TABLE IF NOT EXISTS dqn_final_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            seed INT NOT NULL COMMENT '随机种子',
            segments_count INT NOT NULL COMMENT '分段数量',
            episodes INT NOT NULL COMMENT '训练轮次',
            final_makespan DATETIME COMMENT '最终完工时间',
            final_reward DECIMAL(10,4) COMMENT '最终奖励值',
            final_epsilon DECIMAL(10,6) COMMENT '最终探索率',
            final_std_value DECIMAL(10,4) COMMENT '最终标准差',
            final_monthly_std_segments DECIMAL(10,4) COMMENT '最终月度分段标准差',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            INDEX idx_seed (seed),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN最终结果表'
        """
        
        cursor.execute(create_final_results_table)
        print("✅ dqn_final_results 表创建成功")
        
        # 提交事务
        connection.commit()
        print("✅ 所有表创建完成，事务已提交")
        
        # 检查表是否存在
        tables_to_check = ['dqn_batch_results', 'dqn_training_summary', 'dqn_training_details', 'dqn_final_results']
        
        for table_name in tables_to_check:
            cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
            if cursor.fetchone():
                print(f"✅ 表 {table_name} 存在")
            else:
                print(f"❌ 表 {table_name} 不存在")
        
        cursor.close()
        connection.close()
        print("✅ 数据库连接已关闭")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建表时出错: {e}")
        import traceback
        traceback.print_exc()
        
        # 尝试回滚事务
        try:
            if 'connection' in locals():
                connection.rollback()
                print("🔄 事务已回滚")
        except:
            pass
            
        return False

def check_table_data():
    """检查表中的数据"""
    
    config = get_database_config()
    
    try:
        connection = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset=config['charset']
        )
        
        cursor = connection.cursor()
        
        tables_to_check = ['dqn_batch_results', 'dqn_training_summary', 'dqn_training_details', 'dqn_final_results']
        
        for table_name in tables_to_check:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"📊 表 {table_name} 中有 {count} 条记录")
            
            if count > 0:
                # 显示最新的几条记录
                cursor.execute(f"SELECT * FROM {table_name} ORDER BY created_at DESC LIMIT 3")
                rows = cursor.fetchall()
                print(f"  最新记录:")
                for row in rows:
                    print(f"    {row}")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"❌ 检查表数据时出错: {e}")

if __name__ == "__main__":
    print("🔍 开始检查和创建DQN数据库表...")
    
    # 创建表
    if create_dqn_tables():
        print("\n📊 检查表数据...")
        check_table_data()
        print("\n✅ DQN数据库表检查和创建完成")
    else:
        print("\n❌ DQN数据库表创建失败")

import pymysql
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict
import json
import os

from rules_schedule import Segment, MoldPosition
from config import get_database_config

class MySQLInput:
    def __init__(self, host=None, port=None, user=None, password=None, database=None):
        """
        初始化MySQL连接
        """
        # 使用配置文件中的默认值，如果提供了参数则覆盖
        config = get_database_config()
        self.connection_params = {
            'host': host or config['host'],
            'port': port or config['port'],
            'user': user or config['user'],
            'password': password or config['password'],
            'database': database or config['database'],
            'charset': config['charset'],
            'autocommit': config['autocommit']
        }
        self.connection = None
        
    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(**self.connection_params)
            print("MySQL数据库连接成功")
            return True
        except Exception as e:
            print(f"MySQL数据库连接失败: {e}")
            return False
            
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            print("MySQL数据库连接已关闭")
            
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.disconnect()

    def read_segments_from_db(self):
        """
        从数据库读取分段信息
        """
        if not self.connection:
            print("数据库未连接")
            return []
            
        try:
            query = """
            SELECT 
                id, ship_number, block_number, shape, type,
                length, width, height, weight, area,
                base_start, building_period, earliest_start, latest_start,
                scheduled_start, scheduled_finish, mold_position_id,
                output_value, is_combined, combined_segments, paired_segment,
                placement_type, arranged
            FROM segments 
            ORDER BY earliest_start
            """
            
            df = pd.read_sql(query, self.connection)
            print(f"数据库查询返回了 {len(df)} 条分段记录")
            print(f"分段数据列名: {df.columns.tolist()}")
            
            if len(df) == 0:
                print("警告: 数据库中没有分段数据，请先运行数据导入")
                return []
                
            segments = []
            
            for index, row in df.iterrows():
                # 处理时间字段
                base_start = row['base_start'] if pd.notna(row['base_start']) else None
                earliest_start = row['earliest_start'] if pd.notna(row['earliest_start']) else None
                latest_start = row['latest_start'] if pd.notna(row['latest_start']) else None
                scheduled_start = row['scheduled_start'] if pd.notna(row['scheduled_start']) else None
                scheduled_finish = row['scheduled_finish'] if pd.notna(row['scheduled_finish']) else None
                
                # 处理JSON字段
                combined_segments = json.loads(row['combined_segments']) if row['combined_segments'] else None
                paired_segment = json.loads(row['paired_segment']) if row['paired_segment'] else {}
                
                segment_data = {
                    'id': row['id'],
                    'ship_number': row['ship_number'],
                    'block_number': row['block_number'],
                    'shape': row['shape'],
                    'type': row['type'],
                    'length': row['length'],
                    'width': row['width'],
                    'height': row['height'],
                    'weight': row['weight'],
                    'area': row['area'],
                    'base_start': base_start,
                    'building_period': row['building_period'],
                    'earliest_start': earliest_start,
                    'latest_start': latest_start,
                    'scheduled_start': scheduled_start,
                    'scheduled_finish': scheduled_finish,
                    'mold_position': row['mold_position_id'],
                    'output_value': row['output_value'],
                    'is_combined': row['is_combined'],
                    'combined_segments': combined_segments,
                    'paired_segment': paired_segment,
                    'placement_type': row['placement_type'],
                    'arranged': row['arranged']
                }
                
                segment = Segment(**segment_data)
                segments.append(segment)
                
            print(f"从数据库读取了 {len(segments)} 个分段")
            return segments
            
        except Exception as e:
            print(f"读取分段信息失败: {e}")
            return []

    def read_mold_positions_from_db(self):
        """
        从数据库读取胎位信息
        """
        if not self.connection:
            print("数据库未连接")
            return []
            
        try:
            query = """
            SELECT 
                id, first_level_area, second_level_area, position_ID, description,
                length, width, height, area, load_capacity, labor_team,
                type, placement_type, designated_segment, occupied, current_segment,
                last_finish_time, record, left_area
            FROM mold_positions 
            ORDER BY area
            """
            
            df = pd.read_sql(query, self.connection)
            print(f"数据库查询返回了 {len(df)} 条胎位记录")
            print(f"胎位数据列名: {df.columns.tolist()}")
            
            if len(df) == 0:
                print("警告: 数据库中没有胎位数据，请先运行数据导入")
                return []
            
            mold_positions = []
            
            for index, row in df.iterrows():
                try:
                    # 处理时间字段
                    last_finish_time = row['last_finish_time'] if pd.notna(row['last_finish_time']) else None
                    
                    # 处理JSON字段
                    record = json.loads(row['record']) if row['record'] else []
                    left_area = json.loads(row['left_area']) if row['left_area'] else {}
                    
                    position_data = {
                        'id': row['id'],
                        'first_level_area': row['first_level_area'],
                        'second_level_area': row['second_level_area'],
                        'position_ID': row['position_ID'],
                        'description': row['description'],
                        'length': row['length'],
                        'width': row['width'],
                        'height': row['height'],
                        'area': row['area'],
                        'load_capacity': row['load_capacity'],
                        'labor_team': row['labor_team'],
                        'type': row['type'],
                        'placement_type': row['placement_type'],
                        'designated_segment': row['designated_segment'],
                        'occupied': row['occupied'],
                        'current_segment': row['current_segment'],
                        'last_finish_time': last_finish_time,
                        'record': record,
                        'left_area': left_area,
                        'value': 0,  # 添加缺失的字段
                        'current_value': 0  # 添加缺失的字段
                    }
                    
                    position = MoldPosition(**position_data)
                    mold_positions.append(position)
                    
                except Exception as e:
                    print(f"警告: 处理第 {index+1} 行胎位数据时出错: {e}")
                    print(f"行数据: {row.to_dict()}")
                    continue
                
            print(f"从数据库读取了 {len(mold_positions)} 个胎位")
            return mold_positions
            
        except Exception as e:
            print(f"读取胎位信息失败: {e}")
            import traceback
            traceback.print_exc()
            return []

    def update_segment_scheduling(self, segment, mold_position, start_time, finish_time):
        """
        更新分段调度信息到数据库
        """
        if not self.connection:
            print("数据库未连接")
            return False
            
        try:
            cursor = self.connection.cursor()
            
            # 更新分段信息
            update_query = """
            UPDATE segments 
            SET scheduled_start = %s, scheduled_finish = %s, 
                mold_position_id = %s, arranged = TRUE, updated_at = NOW()
            WHERE id = %s
            """
            
            cursor.execute(update_query, (
                start_time,
                finish_time,
                mold_position.id if mold_position else None,
                segment.id
            ))
            
            # 更新胎位信息
            if mold_position:
                # 更新胎位记录
                record = mold_position.record.copy()
                record.append(segment.id)
                
                update_position_query = """
                UPDATE mold_positions 
                SET occupied = TRUE, current_segment = %s, last_finish_time = %s,
                    record = %s, updated_at = NOW()
                WHERE id = %s
                """
                
                cursor.execute(update_position_query, (
                    segment.block_number,
                    finish_time,
                    json.dumps(record),
                    mold_position.id
                ))
            
            cursor.close()
            return True
            
        except Exception as e:
            print(f"更新分段调度信息失败: {e}")
            return False

    def save_scheduling_result(self, task_name, description, algorithm_type, rule, 
                              total_segments, scheduled_segments, abnormal_segments, 
                              max_makespan, max_finish_time, result_file_path=None):
        """
        保存调度结果到数据库
        """
        if not self.connection:
            print("数据库未连接")
            return None
            
        try:
            cursor = self.connection.cursor()
            
            insert_query = """
            INSERT INTO scheduling_results 
            (name, description, algorithm_type, rule, total_segments, scheduled_segments,
             abnormal_segments, max_makespan, max_finish_time, result_file_path, status,
             started_at, completed_at, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
            """
            
            cursor.execute(insert_query, (
                task_name,
                description,
                algorithm_type,
                rule,
                total_segments,
                scheduled_segments,
                abnormal_segments,
                max_makespan,
                max_finish_time,
                result_file_path,
                'completed',
                datetime.now(),
                datetime.now()
            ))
            
            result_id = cursor.lastrowid
            cursor.close()
            
            print(f"调度结果已保存到数据库，ID: {result_id}")
            return result_id
            
        except Exception as e:
            print(f"保存调度结果失败: {e}")
            return None

    def reset_scheduling_data(self):
        """
        重置调度数据，清空已安排的调度信息
        """
        if not self.connection:
            print("数据库未连接")
            return False
            
        try:
            cursor = self.connection.cursor()
            
            # 重置分段信息
            reset_segments_query = """
            UPDATE segments 
            SET scheduled_start = NULL, scheduled_finish = NULL, 
                mold_position_id = NULL, arranged = FALSE, updated_at = NOW()
            """
            cursor.execute(reset_segments_query)
            
            # 重置胎位信息
            reset_positions_query = """
            UPDATE mold_positions 
            SET occupied = FALSE, current_segment = NULL, last_finish_time = NULL,
                record = '[]', left_area = '{}', updated_at = NOW()
            """
            cursor.execute(reset_positions_query)
            
            cursor.close()
            print("调度数据已重置")
            return True
            
        except Exception as e:
            print(f"重置调度数据失败: {e}")
            return False

    def get_earliest_start_time(self, segments):
        """
        获取所有分段中的最早开始时间
        """
        if not segments:
            return datetime.now()
        
        earliest_times = []
        for segment in segments:
            if segment.earliest_start:
                earliest_times.append(segment.earliest_start)
        
        if earliest_times:
            return min(earliest_times)
        else:
            return datetime.now()

    def save_training_progress(self, episode, total_episodes, seed, segments_count, makespan, reward, epsilon, std_value, monthly_std_segments):
        """
        保存训练进度到MySQL数据库
        """
        if not self.connection:
            print("数据库未连接")
            return False
            
        try:
            cursor = self.connection.cursor()
            
            insert_query = """
            INSERT INTO dqn_training_progress 
            (episode, total_episodes, seed, segments_count, makespan, reward, epsilon, 
             std_value, monthly_std_segments, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """
            
            cursor.execute(insert_query, (
                episode, total_episodes, seed, segments_count, makespan, reward, epsilon,
                std_value, monthly_std_segments
            ))
            
            cursor.close()
            return True
            
        except Exception as e:
            print(f"保存训练进度失败: {e}")
            return False

    def save_batch_training_results(self, batch_num, seed, segments_count, episodes_completed, 
                                   makespan_history, reward_history, epsilon_history, 
                                   std_value_history, std_segments_history,
                                   best_makespan_episode, best_std_dev_velue_episode, 
                                   best_monthly_std_segments_episode):
        """
        保存批量训练结果到MySQL数据库
        """
        if not self.connection:
            print("❌ 数据库未连接")
            return False
            
        try:
            cursor = self.connection.cursor()
            
            # 检查表是否存在
            check_table_query = "SHOW TABLES LIKE 'dqn_batch_results'"
            cursor.execute(check_table_query)
            if not cursor.fetchone():
                print("❌ 表 dqn_batch_results 不存在，请先创建表")
                cursor.close()
                return False
            
            # 保存批量训练结果
            insert_query = """
            INSERT INTO dqn_batch_results 
            (batch_num, seed, segments_count, episodes_completed, 
             makespan_history, reward_history, epsilon_history, 
             std_value_history, std_segments_history,
             best_makespan_episode, best_std_dev_velue_episode, 
             best_monthly_std_segments_episode, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """
            
            # 准备数据，确保JSON序列化不会出错
            try:
                makespan_json = json.dumps(makespan_history, default=str) if makespan_history else '[]'
                reward_json = json.dumps(reward_history, default=str) if reward_history else '[]'
                epsilon_json = json.dumps(epsilon_history, default=str) if epsilon_history else '[]'
                std_value_json = json.dumps(std_value_history, default=str) if std_value_history else '[]'
                std_segments_json = json.dumps(std_segments_history, default=str) if std_segments_history else '[]'
                best_makespan_json = json.dumps(best_makespan_episode, default=str) if best_makespan_episode else '[]'
                best_std_dev_json = json.dumps(best_std_dev_velue_episode, default=str) if best_std_dev_velue_episode else '[]'
                best_monthly_std_json = json.dumps(best_monthly_std_segments_episode, default=str) if best_monthly_std_segments_episode else '[]'
            except Exception as json_error:
                print(f"❌ JSON序列化失败: {json_error}")
                cursor.close()
                return False
            
            # 执行插入
            cursor.execute(insert_query, (
                batch_num, seed, segments_count, episodes_completed,
                makespan_json, reward_json, epsilon_json, std_value_json, 
                std_segments_json, best_makespan_json, best_std_dev_json, best_monthly_std_json
            ))
            
            # 提交事务
            self.connection.commit()
            
            # 获取插入的ID
            inserted_id = cursor.lastrowid
            print(f"✅ 批量训练结果已保存到dqn_batch_results表，ID: {inserted_id}")
            
            cursor.close()
            return True
            
        except Exception as e:
            print(f"❌ 保存批量训练结果失败: {e}")
            # 回滚事务
            try:
                self.connection.rollback()
            except:
                pass
            return False

    def save_training_results(self, seed, segments_count, episodes, training_data):
        """
        保存完整训练结果到MySQL数据库
        """
        if not self.connection:
            print("❌ 数据库未连接")
            return False
            
        try:
            cursor = self.connection.cursor()
            
            # 检查表是否存在
            check_summary_table = "SHOW TABLES LIKE 'dqn_training_summary'"
            check_detail_table = "SHOW TABLES LIKE 'dqn_training_details'"
            cursor.execute(check_summary_table)
            if not cursor.fetchone():
                print("❌ 表 dqn_training_summary 不存在，请先创建表")
                cursor.close()
                return False
                
            cursor.execute(check_detail_table)
            if not cursor.fetchone():
                print("❌ 表 dqn_training_details 不存在，请先创建表")
                cursor.close()
                return False
            
            # 保存训练摘要
            summary_query = """
            INSERT INTO dqn_training_summary 
            (seed, segments_count, episodes, total_episodes, created_at)
            VALUES (%s, %s, %s, %s, NOW())
            """
            
            cursor.execute(summary_query, (seed, segments_count, episodes, len(training_data)))
            summary_id = cursor.lastrowid
            
            # 保存详细训练数据
            for data in training_data:
                detail_query = """
                INSERT INTO dqn_training_details 
                (summary_id, episode, makespan, reward, epsilon, load_balance, std_segments, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
                """
                
                cursor.execute(detail_query, (
                    summary_id, data['episode'], data['makespan'], data['reward'],
                    data['epsilon'], data['load_balance'], data['std_segments']
                ))
            
            # 提交事务
            self.connection.commit()
            print(f"✅ 训练结果已保存到数据库，摘要ID: {summary_id}")
            
            cursor.close()
            return True
            
        except Exception as e:
            print(f"❌ 保存训练结果失败: {e}")
            # 回滚事务
            try:
                self.connection.rollback()
            except:
                pass
            return False

    def save_final_scheduling_result(self, seed, segments_count, episodes, final_makespan, 
                                   final_reward, final_epsilon, final_std_value, final_monthly_std_segments):
        """
        保存最终调度结果到MySQL数据库
        """
        if not self.connection:
            print("❌ 数据库未连接")
            return None
            
        try:
            cursor = self.connection.cursor()
            
            # 检查表是否存在
            check_table_query = "SHOW TABLES LIKE 'dqn_final_results'"
            cursor.execute(check_table_query)
            if not cursor.fetchone():
                print("❌ 表 dqn_final_results 不存在，请先创建表")
                cursor.close()
                return None
            
            insert_query = """
            INSERT INTO dqn_final_results 
            (seed, segments_count, episodes, final_makespan, final_reward, 
             final_epsilon, final_std_value, final_monthly_std_segments, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """
            
            cursor.execute(insert_query, (
                seed, segments_count, episodes, final_makespan, final_reward,
                final_epsilon, final_std_value, final_monthly_std_segments
            ))
            
            # 提交事务
            self.connection.commit()
            
            result_id = cursor.lastrowid
            print(f"✅ 最终调度结果已保存到dqn_final_results表，ID: {result_id}")
            
            cursor.close()
            return result_id
            
        except Exception as e:
            print(f"❌ 保存最终调度结果失败: {e}")
            # 回滚事务
            try:
                self.connection.rollback()
            except:
                pass
            return None


def input_info_from_mysql():
    """
    从MySQL数据库读取输入信息
    """
    mysql_input = MySQLInput()
    
    with mysql_input:
        # 读取分段信息
        segments = mysql_input.read_segments_from_db()
        
        # 读取胎位信息
        mold_positions = mysql_input.read_mold_positions_from_db()
        
        # 获取最早开始时间
        earliest_start_time = mysql_input.get_earliest_start_time(segments)
        
        print(f"分段数量: {len(segments)}")
        print(f"胎位数量: {len(mold_positions)}")
        print(f"最早开始时间: {earliest_start_time}")
        
        return segments, mold_positions, earliest_start_time


if __name__ == "__main__":
    # 测试数据库连接和读取
    segments, mold_positions, earliest_start_time = input_info_from_mysql()
    print("数据读取完成") 

import pandas as pd
import pymysql
from datetime import datetime
import json
import os

from rules_schedule import Segment, MoldPosition
from config import get_database_config, get_file_paths

class ExcelToMySQLImporter:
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

    def import_segments_from_excel(self, excel_file_path):
        """
        从Excel文件导入分段信息到数据库
        """
        if not self.connection:
            print("数据库未连接")
            return False
            
        try:
            # 读取Excel文件
            df = pd.read_excel(excel_file_path)
            df.columns = df.columns.str.strip()  # 去除列名两端的空格
            df.columns = df.columns.str.replace(' ', '')  # 去除列名中的空格
            print("修正后的列名：", df.columns)
            
            # 过滤空行和无效数据
            df = df.dropna(subset=['分段号'])  # 删除分段号为空的记录
            df = df[df['分段号'].astype(str).str.strip() != '']  # 删除分段号为空的字符串记录
            
            cursor = self.connection.cursor()
            
            # 清空现有数据
            cursor.execute("DELETE FROM segments")
            
            for index, row in df.iterrows():
                # 处理时间字段
                base_start = row.get('上胎日期')
                earliest_start = row.get('最早开工时间')
                latest_start = row.get('最晚开工时间')
                
                # 转换时间格式
                if pd.notna(base_start):
                    if isinstance(base_start, str):
                        base_start = datetime.strptime(base_start, '%Y-%m-%d')
                    elif isinstance(base_start, datetime):
                        base_start = base_start
                    else:
                        base_start = pd.to_datetime(base_start)
                else:
                    base_start = datetime.now()
                
                if pd.notna(earliest_start):
                    if isinstance(earliest_start, str):
                        earliest_start = datetime.strptime(earliest_start, '%Y-%m-%d')
                    elif isinstance(earliest_start, datetime):
                        earliest_start = earliest_start
                    else:
                        earliest_start = pd.to_datetime(earliest_start)
                else:
                    earliest_start = base_start
                
                if pd.notna(latest_start):
                    if isinstance(latest_start, str):
                        latest_start = datetime.strptime(latest_start, '%Y-%m-%d')
                    elif isinstance(latest_start, datetime):
                        latest_start = latest_start
                    else:
                        latest_start = pd.to_datetime(latest_start)
                else:
                    latest_start = earliest_start + pd.Timedelta(days=30)
                
                # 计算投影面积
                area = row.get('投影面积', 0)
                if area == 0:
                    length = row.get('长', 0)
                    width = row.get('宽', 0)
                    area = length * width
                
                insert_query = """
                INSERT INTO segments 
                (ship_number, block_number, shape, type, length, width, height, weight, area,
                 base_start, building_period, earliest_start, latest_start, output_value,
                 is_combined, combined_segments, paired_segment, placement_type, arranged,
                 created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                """
                
                cursor.execute(insert_query, (
                    str(row.get('船号', '')) if pd.notna(row.get('船号')) else '',
                    str(row.get('分段号', '')) if pd.notna(row.get('分段号')) else '',
                    str(row.get('分段类型', '平')) if pd.notna(row.get('分段类型')) else '平',
                    str(row.get('分段类型', '通用')) if pd.notna(row.get('分段类型')) else '通用',
                    float(row.get('长', 0)) if pd.notna(row.get('长')) else 0,
                    float(row.get('宽', 0)) if pd.notna(row.get('宽')) else 0,
                    float(row.get('高度', 0)) if pd.notna(row.get('高度')) else 0,
                    float(row.get('分段重量', 0)) if pd.notna(row.get('分段重量')) else 0,
                    area,
                    base_start,
                    int(row.get('胎位周期', 0)) if pd.notna(row.get('胎位周期')) else 0,
                    earliest_start,
                    latest_start,
                    float(row.get('分段产出', 0)) if pd.notna(row.get('分段产出')) else 0,
                    False,  # is_combined
                    None,   # combined_segments
                    '{}',   # paired_segment
                    str(row.get('分段类型', '平')) if pd.notna(row.get('分段类型')) else '平',
                    False   # arranged
                ))
            
            cursor.close()
            print(f"成功导入 {len(df)} 条分段记录")
            return True
            
        except Exception as e:
            print(f"导入分段信息失败: {e}")
            return False

    def import_mold_positions_from_excel(self, excel_file_path):
        """
        从Excel文件导入胎位信息到数据库
        """
        if not self.connection:
            print("数据库未连接")
            return False
            
        try:
            # 读取Excel文件
            df = pd.read_excel(excel_file_path)
            print("胎位信息列名：", df.columns.tolist())
            
            # 过滤空行和无效数据
            df = df.dropna(subset=['胎位描述'])  # 删除胎位描述为空的记录
            df = df[df['胎位描述'].astype(str).str.strip() != '']  # 删除胎位描述为空的字符串记录
            
            cursor = self.connection.cursor()
            
            # 清空现有数据
            cursor.execute("DELETE FROM mold_positions")
            
            for index, row in df.iterrows():
                try:
                    # 处理尺寸字段
                    size_str = str(row.get('尺寸', '0*0'))
                    if '*' in size_str:
                        try:
                            length, width = map(float, size_str.split('*'))
                        except ValueError:
                            print(f"警告: 无法解析尺寸 '{size_str}'，使用默认值")
                            length, width = 0, 0
                    else:
                        length, width = 0, 0
                    
                    # 计算投影面积
                    area = length * width
                    
                    # 获取其他字段，使用get方法避免KeyError，并处理NaN值
                    first_level_area = str(row.get('一级区域', '')) if pd.notna(row.get('一级区域')) else ''
                    second_level_area = str(row.get('二级区域', '')) if pd.notna(row.get('二级区域')) else ''
                    position_ID = str(row.get('胎位编号', '')) if pd.notna(row.get('胎位编号')) else ''
                    description = str(row.get('胎位描述', '')) if pd.notna(row.get('胎位描述')) else ''
                    # 处理高度限制，可能包含单位'M'
                    height_str = str(row.get('高度限制(M)', 0)) if pd.notna(row.get('高度限制(M)')) else '0'
                    if height_str.endswith('M'):
                        height = float(height_str[:-1])  # 去掉'M'后缀
                    else:
                        height = float(height_str)
                    load_capacity = float(row.get('起重能力(T)', 0)) if pd.notna(row.get('起重能力(T)')) else 0
                    labor_team = str(row.get('劳务队', '')) if pd.notna(row.get('劳务队')) else ''
                    designated_segment = row.get('指定分段') if pd.notna(row.get('指定分段')) else None
                    placement_type = str(row.get('分段类型', '通用')) if pd.notna(row.get('分段类型')) else '通用'
                    type_value = str(row.get('属性', '通用')) if pd.notna(row.get('属性')) else '通用'
                    
                    insert_query = """
                    INSERT INTO mold_positions 
                    (first_level_area, second_level_area, position_ID, description, length, width, height, area,
                     load_capacity, labor_team, type, placement_type, designated_segment, occupied,
                     current_segment, last_finish_time, record, left_area, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                    """
                    
                    cursor.execute(insert_query, (
                        first_level_area,
                        second_level_area,
                        position_ID,
                        description,
                        length,
                        width,
                        height,
                        area,
                        load_capacity,
                        labor_team,
                        type_value,
                        placement_type,
                        designated_segment,
                        False,  # occupied
                        None,   # current_segment
                        None,   # last_finish_time
                        '[]',   # record
                        '{}'    # left_area
                    ))
                    
                except Exception as e:
                    print(f"警告: 处理第 {index+1} 行时出错: {e}")
                    print(f"行数据: {row.to_dict()}")
                    continue
            
            cursor.close()
            print(f"成功导入 {len(df)} 条胎位记录")
            return True
            
        except Exception as e:
            print(f"导入胎位信息失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def import_initial_positions_from_excel(self, excel_file_path):
        """
        从Excel文件导入初始胎位信息并更新胎位状态
        """
        if not self.connection:
            print("数据库未连接")
            return False
            
        try:
            # 读取Excel文件
            df = pd.read_excel(excel_file_path)
            print("初始胎位信息列名：", df.columns)
            
            # 过滤空行和无效数据
            df = df.dropna(subset=['胎位描述'])  # 删除胎位描述为空的记录
            df = df[df['胎位描述'].astype(str).str.strip() != '']  # 删除胎位描述为空的字符串记录
            
            cursor = self.connection.cursor()
            
            for index, row in df.iterrows():
                # 处理时间字段
                earliest_start_time = row.get('最早开工时间')
                last_finish_time = row.get('预期完工时间')
                
                if pd.notna(earliest_start_time):
                    if isinstance(earliest_start_time, str):
                        earliest_start_time = datetime.strptime(earliest_start_time, '%Y-%m-%d')
                    elif isinstance(earliest_start_time, datetime):
                        earliest_start_time = earliest_start_time
                    else:
                        earliest_start_time = pd.to_datetime(earliest_start_time)
                
                if pd.notna(last_finish_time):
                    if isinstance(last_finish_time, str):
                        last_finish_time = datetime.strptime(last_finish_time, '%Y-%m-%d')
                    elif isinstance(last_finish_time, datetime):
                        last_finish_time = last_finish_time
                    else:
                        last_finish_time = pd.to_datetime(last_finish_time)
                
                # 更新胎位信息
                update_query = """
                UPDATE mold_positions 
                SET occupied = TRUE, current_segment = %s, last_finish_time = %s,
                    record = JSON_ARRAY(%s), updated_at = NOW()
                WHERE description = %s
                """
                
                cursor.execute(update_query, (
                    row.get('分段号', ''),
                    last_finish_time,
                    row.get('分段号', ''),
                    row.get('胎位描述', '')
                ))
                
                # 更新分段信息
                segment_update_query = """
                UPDATE segments 
                SET scheduled_start = %s, scheduled_finish = %s, arranged = TRUE, updated_at = NOW()
                WHERE block_number = %s
                """
                
                cursor.execute(segment_update_query, (
                    earliest_start_time,
                    last_finish_time,
                    row.get('分段号', '')
                ))
            
            cursor.close()
            print(f"成功更新 {len(df)} 条初始胎位信息")
            return True
            
        except Exception as e:
            print(f"更新初始胎位信息失败: {e}")
            return False

def main():
    """
    主函数：导入所有Excel文件到数据库
    """
    # 使用配置文件中的文件路径
    file_paths = get_file_paths()
    segment_file_path = file_paths['segment_file']
    position_file_path = file_paths['position_file']
    initial_position_file_path = file_paths['initial_position_file']
    
    importer = ExcelToMySQLImporter()
    
    with importer:
        # 导入分段信息
        if os.path.exists(segment_file_path):
            print("开始导入分段信息...")
            importer.import_segments_from_excel(segment_file_path)
        else:
            print(f"分段信息文件不存在: {segment_file_path}")
        
        # 导入胎位信息
        if os.path.exists(position_file_path):
            print("开始导入胎位信息...")
            importer.import_mold_positions_from_excel(position_file_path)
        else:
            print(f"胎位信息文件不存在: {position_file_path}")
        
        # 导入初始胎位信息
        if os.path.exists(initial_position_file_path):
            print("开始导入初始胎位信息...")
            importer.import_initial_positions_from_excel(initial_position_file_path)
        else:
            print(f"初始胎位信息文件不存在: {initial_position_file_path}")
    
    print("数据导入完成！")

if __name__ == "__main__":
    main() 
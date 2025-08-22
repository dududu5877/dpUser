import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
import traceback
import shutil

# 添加算法文件路径到系统路径
ALGORITHM_PATH = os.path.join(settings.BASE_DIR, '..', 'taiweifenduansuanfa')
sys.path.insert(0, ALGORITHM_PATH)

# 全局变量，用于存储导入的模块
ExcelToMySQLImporter = None
input_info = None
BuildMold = None
InitialPosition = None
read_segments = None
SchedulingSystem = None
Segment = None
MoldPosition = None
CombinedSegment = None
SchedulingEnvironment = None
DQNAgent = None
SchedulingDataset = None

def _import_algorithm_modules():
    """动态导入算法模块，避免在Django启动时导入失败"""
    global ExcelToMySQLImporter, input_info, BuildMold, InitialPosition, read_segments
    global SchedulingSystem, Segment, MoldPosition, CombinedSegment
    global SchedulingEnvironment, DQNAgent, SchedulingDataset
    
    try:
        from input import input_info, BuildMold, InitialPosition, read_segments
        from rules_schedule import SchedulingSystem, Segment, MoldPosition, CombinedSegment
        from main_CGDQN_pytorch_balance import SchedulingEnvironment, DQNAgent, SchedulingDataset
        # 导入Excel导入模块
        from import_excel_to_mysql import ExcelToMySQLImporter
        print(f"✅ 成功导入所有算法模块")
        return True
    except ImportError as e:
        print(f"⚠️ 导入算法模块失败: {e}")
        print(f"算法路径: {ALGORITHM_PATH}")
        print(f"当前路径: {os.getcwd()}")
        print(f"⚠️ 算法功能将不可用，但Django服务仍可正常运行")
        print(f"⚠️ 如需使用算法功能，请安装必要的依赖包")
        return False

# 尝试导入算法模块
_algorithm_modules_available = _import_algorithm_modules()


class AlgorithmService:
    """算法服务类，封装所有核心算法功能"""
    
    def __init__(self):
        self.algorithm_path = ALGORITHM_PATH
        self.data_import_path = os.path.join(ALGORITHM_PATH, '数据导入')
        self.data_export_path = os.path.join(ALGORITHM_PATH, '数据导出')
        
        # 确保导出目录存在
        os.makedirs(self.data_export_path, exist_ok=True)
    
    def import_excel_to_database(self, uploaded_file):
        """
        使用import_excel_to_mysql.py将Excel文件导入数据库
        
        Args:
            uploaded_file: UploadedFile实例
        
        Returns:
            dict: 导入结果
        """
        try:
            # 构建正确的文件路径 - 基于项目根目录
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            file_path = os.path.join(project_root, uploaded_file.file_path)
            
            print(f"项目根目录: {project_root}")
            print(f"文件相对路径: {uploaded_file.file_path}")
            print(f"构建的绝对路径: {file_path}")
            
            # 如果文件不存在，尝试其他路径构建方式
            if not os.path.exists(file_path):
                # 尝试基于当前工作目录的路径
                current_dir = os.getcwd()
                file_path = os.path.join(current_dir, uploaded_file.file_path)
                print(f"尝试基于当前目录的路径: {file_path}")
                
                if not os.path.exists(file_path):
                    # 尝试基于settings.BASE_DIR的路径
                    from django.conf import settings
                    base_dir = settings.BASE_DIR
                    file_path = os.path.join(base_dir, '..', uploaded_file.file_path)
                    file_path = os.path.abspath(file_path)
                    print(f"尝试基于BASE_DIR的路径: {file_path}")
                    
                    if not os.path.exists(file_path):
                        # 最后尝试：直接构建绝对路径
                        # 假设文件保存在项目根目录下的taiweifenduansuanfa/数据导入/目录
                        import sys
                        script_dir = os.path.dirname(os.path.abspath(__file__))
                        backend_dir = os.path.dirname(script_dir)
                        project_dir = os.path.dirname(backend_dir)
                        file_path = os.path.join(project_dir, uploaded_file.file_path)
                        print(f"尝试基于脚本目录的路径: {file_path}")
            
            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            # 创建Excel导入器实例
            importer = ExcelToMySQLImporter()
            
            # 根据文件类型调用相应的导入方法
            if uploaded_file.file_type == 'segment':
                print(f"开始导入分段信息: {file_path}")
                success = importer.import_segments_from_excel(file_path)
                if success:
                    return {
                        'success': True,
                        'message': '分段信息导入成功',
                        'total_records': '已从数据库获取',
                        'valid_records': '已从数据库获取',
                        'invalid_records': 0,
                        'import_method': 'import_excel_to_mysql'
                    }
                else:
                    raise Exception("分段信息导入失败")
                    
            elif uploaded_file.file_type == 'mold':
                print(f"开始导入胎位信息: {file_path}")
                success = importer.import_mold_positions_from_excel(file_path)
                if success:
                    return {
                        'success': True,
                        'message': '胎位信息导入成功',
                        'total_records': '已从数据库获取',
                        'valid_records': '已从数据库获取',
                        'invalid_records': 0,
                        'import_method': 'import_excel_to_mysql'
                    }
                else:
                    raise Exception("胎位信息导入失败")
                    
            elif uploaded_file.file_type == 'init_position':
                print(f"开始导入初始胎位信息: {file_path}")
                success = importer.import_initial_positions_from_excel(file_path)
                if success:
                    return {
                        'success': True,
                        'message': '初始胎位信息导入成功',
                        'total_records': '已从数据库获取',
                        'valid_records': '已从数据库获取',
                        'invalid_records': 0,
                        'import_method': 'import_excel_to_mysql'
                    }
                else:
                    raise Exception("初始胎位信息导入失败")
                    
            else:
                raise ValueError(f"不支持的文件类型: {uploaded_file.file_type}")
                
        except Exception as e:
            error_message = f"Excel导入数据库失败: {str(e)}\n{traceback.format_exc()}"
            print(error_message)
            raise Exception(error_message)

    def import_excel_to_database_direct(self, file_path, uploaded_file):
        """
        直接使用文件路径导入Excel文件到数据库（避免路径解析问题）
        
        Args:
            file_path: 文件的绝对路径
            uploaded_file: UploadedFile实例
        
        Returns:
            dict: 导入结果
        """
        try:
            print(f"直接导入文件: {file_path}")
            
            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            # 检查ExcelToMySQLImporter是否已导入
            global ExcelToMySQLImporter
            if ExcelToMySQLImporter is None:
                # 尝试重新导入
                try:
                    from import_excel_to_mysql import ExcelToMySQLImporter
                    print("重新导入ExcelToMySQLImporter成功")
                except ImportError as e:
                    raise ImportError(f"无法导入ExcelToMySQLImporter: {e}")
            
            # 创建Excel导入器实例并建立数据库连接
            importer = ExcelToMySQLImporter()
            if not importer.connect():
                raise Exception("无法连接到数据库")
            
            # 根据文件类型调用相应的导入方法
            if uploaded_file.file_type == 'segment':
                print(f"开始导入分段信息: {file_path}")
                success = importer.import_segments_from_excel(file_path)
                if success:
                    # 关闭数据库连接
                    importer.disconnect()
                    return {
                        'success': True,
                        'message': '分段信息导入成功',
                        'total_records': '已从数据库获取',
                        'valid_records': '已从数据库获取',
                        'invalid_records': 0,
                        'import_method': 'import_excel_to_mysql_direct'
                    }
                else:
                    raise Exception("分段信息导入失败")
                    
            elif uploaded_file.file_type == 'mold':
                print(f"开始导入胎位信息: {file_path}")
                success = importer.import_mold_positions_from_excel(file_path)
                if success:
                    # 关闭数据库连接
                    importer.disconnect()
                    return {
                        'success': True,
                        'message': '胎位信息导入成功',
                        'total_records': '已从数据库获取',
                        'valid_records': '已从数据库获取',
                        'invalid_records': 0,
                        'import_method': 'import_excel_to_mysql_direct'
                    }
                else:
                    raise Exception("胎位信息导入失败")
                    
            elif uploaded_file.file_type == 'init_position':
                print(f"开始导入初始胎位信息: {file_path}")
                success = importer.import_initial_positions_from_excel(file_path)
                if success:
                    # 关闭数据库连接
                    importer.disconnect()
                    return {
                        'success': True,
                        'message': '初始胎位信息导入成功',
                        'total_records': '已从数据库获取',
                        'valid_records': '已从数据库获取',
                        'invalid_records': 0,
                        'import_method': 'import_excel_to_mysql_direct'
                    }
                else:
                    raise Exception("初始胎位信息导入失败")
                    
            else:
                raise ValueError(f"不支持的文件类型: {uploaded_file.file_type}")
                
        except Exception as e:
            # 确保关闭数据库连接
            if 'importer' in locals():
                importer.disconnect()
            error_message = f"直接Excel导入数据库失败: {str(e)}\n{traceback.format_exc()}"
            print(error_message)
            raise Exception(error_message)
    
    def get_data_from_database(self, scheduling_result=None):
        """
        从数据库直接读取数据用于算法执行
        
        Args:
            scheduling_result: SchedulingResult实例，可选
        
        Returns:
            tuple: (segments, mold_positions, earliest_time)
        """
        from ..models import Segment, MoldPosition
        
        try:
            # 获取所有分段数据
            segment_objects = Segment.objects.all()
            segments = []
            
            for segment_obj in segment_objects:
                # 转换为算法需要的Segment对象
                segment = Segment(
                    id=segment_obj.id,
                    ship_number=segment_obj.ship_number,
                    block_number=segment_obj.block_number,
                    shape=segment_obj.shape,
                    type=segment_obj.type,
                    length=segment_obj.length,
                    width=segment_obj.width,
                    height=segment_obj.height,
                    weight=segment_obj.weight,
                    base_start=segment_obj.base_start,
                    building_period=segment_obj.building_period,
                    earliest_start=segment_obj.earliest_start,
                    latest_start=segment_obj.latest_start,
                    output_value=segment_obj.output_value,
                    area=segment_obj.area,
                    placement_type=segment_obj.placement_type,
                    arranged=segment_obj.arranged,
                    scheduled_start=segment_obj.scheduled_start,
                    scheduled_finish=segment_obj.scheduled_finish,
                    mold_position=segment_obj.mold_position,
                    is_combined=segment_obj.is_combined,
                    combined_segments=segment_obj.combined_segments,
                    paired_segment=segment_obj.paired_segment,
                    delay=segment_obj.delay,
                    is_fixed=segment_obj.is_fixed
                )
                segments.append(segment)
            
            # 获取所有胎位数据
            mold_objects = MoldPosition.objects.all()
            mold_positions = []
            
            for mold_obj in mold_objects:
                # 转换为算法需要的MoldPosition对象
                mold_position = MoldPosition(
                    id=mold_obj.id,
                    position_ID=mold_obj.position_ID,
                    description=mold_obj.description,
                    first_level_area=mold_obj.first_level_area,
                    second_level_area=mold_obj.second_level_area,
                    length=mold_obj.length,
                    width=mold_obj.width,
                    height=mold_obj.height,
                    area=mold_obj.area,
                    load_capacity=mold_obj.load_capacity,
                    labor_team=mold_obj.labor_team,
                    type=mold_obj.type,
                    placement_type=mold_obj.placement_type,
                    designated_segment=mold_obj.designated_segment,
                    occupied=mold_obj.occupied,
                    current_segment=mold_obj.current_segment,
                    last_finish_time=mold_obj.last_finish_time,
                    record=mold_obj.record,
                    left_area=mold_obj.left_area,
                    is_mobile=mold_obj.is_mobile
                )
                mold_positions.append(mold_position)
            
            # 计算最早时间
            earliest_time = timezone.now()
            if segments:
                earliest_start_times = [s.base_start for s in segments if s.base_start]
                if earliest_start_times:
                    earliest_time = min(earliest_start_times)
            
            return segments, mold_positions, earliest_time
            
        except Exception as e:
            error_message = f"从数据库读取数据失败: {str(e)}\n{traceback.format_exc()}"
            if scheduling_result:
                scheduling_result.fail_processing(error_message)
            raise Exception(error_message)
    
    def process_uploaded_file(self, uploaded_file):
        """
        处理上传的文件，优先使用import_excel_to_mysql.py导入数据库
        
        Args:
            uploaded_file: UploadedFile实例
        
        Returns:
            dict: 处理结果
        """
        try:
            uploaded_file.processing_status = 'processing'
            uploaded_file.save()
            
            # 优先尝试使用import_excel_to_mysql.py导入数据库
            try:
                print(f"尝试使用import_excel_to_mysql.py导入文件: {uploaded_file.original_name}")
                result = self.import_excel_to_database(uploaded_file)
                
                # 标记为已处理
                uploaded_file.mark_as_processed(
                    total_records=result.get('total_records', 0),
                    valid_records=result.get('valid_records', 0),
                    invalid_records=result.get('invalid_records', 0)
                )
                
                return result
                
            except Exception as excel_import_error:
                print(f"Excel导入失败，回退到原有处理方式: {excel_import_error}")
                
                # 如果Excel导入失败，回退到原有的处理方式
                try:
                    # 构建正确的文件路径
                    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                    file_path = os.path.join(project_root, uploaded_file.file_path)
                    
                    if not os.path.exists(file_path):
                        # 尝试其他路径
                        current_dir = os.getcwd()
                        file_path = os.path.join(current_dir, uploaded_file.file_path)
                        
                        if not os.path.exists(file_path):
                            from django.conf import settings
                            base_dir = settings.BASE_DIR
                            file_path = os.path.join(base_dir, '..', uploaded_file.file_path)
                            file_path = os.path.abspath(file_path)
                    
                    # 读取Excel文件
                    df = pd.read_excel(file_path)
                    
                    # 根据文件类型处理数据
                    if uploaded_file.file_type == 'mold':
                        result = self._process_mold_file(df, uploaded_file)
                    elif uploaded_file.file_type == 'segment':
                        result = self._process_segment_file(df, uploaded_file)
                    elif uploaded_file.file_type == 'init_position':
                        result = self._process_init_position_file(df, uploaded_file)
                    else:
                        raise ValueError(f"不支持的文件类型: {uploaded_file.file_type}")
                    
                    # 标记为已处理
                    uploaded_file.mark_as_processed(
                        total_records=result['total_records'],
                        valid_records=result['valid_records'],
                        invalid_records=result['invalid_records']
                    )
                    
                    return result
                    
                except Exception as fallback_error:
                    # 两种方式都失败了
                    error_message = f"所有处理方式都失败:\n1. Excel导入失败: {excel_import_error}\n2. 原有处理失败: {fallback_error}"
                    uploaded_file.mark_as_failed(error_message)
                    raise Exception(error_message)
            
        except Exception as e:
            error_message = f"处理文件失败: {str(e)}\n{traceback.format_exc()}"
            uploaded_file.mark_as_failed(error_message)
            raise Exception(error_message)
    
    def _process_mold_file(self, df, uploaded_file):
        """处理胎位信息文件"""
        from ..models import MoldPosition
        
        total_records = len(df)
        valid_records = 0
        invalid_records = 0
        
        for index, row in df.iterrows():
            try:
                # 提取数据
                id = row.get("序号", index + 1)
                first_level_area = row.get("一级区域", "")
                second_level_area = row.get('二级区域', "")
                position_ID = row.get("胎位编号", "")
                description = row.get('胎位描述', "")
                
                # 处理尺寸信息
                size_str = row.get('尺寸', '0*0')
                if isinstance(size_str, str) and '*' in size_str:
                    length, width = map(float, size_str.split('*'))
                else:
                    length, width = 0, 0
                
                load_capacity = row.get('起重能力(T)', 0)
                height = row.get('高度限制(M)', 0)
                labor_team = row.get('劳务队', "")
                designated_segment = row.get('指定分段', "")
                placement_type = row.get('分段类型', "通用")
                type = row.get('属性', "通用")
                area = length * width
                
                # 创建或更新胎位对象
                mold_position, created = MoldPosition.objects.update_or_create(
                    position_ID=position_ID,
                    defaults={
                        'first_level_area': first_level_area,
                        'second_level_area': second_level_area,
                        'description': description,
                        'length': length,
                        'width': width,
                        'height': height,
                        'area': area,
                        'load_capacity': load_capacity,
                        'labor_team': labor_team,
                        'designated_segment': designated_segment,
                        'placement_type': placement_type,
                        'type': type,
                    }
                )
                
                valid_records += 1
                
            except Exception as e:
                invalid_records += 1
                print(f"处理胎位信息第{index+1}行失败: {e}")
        
        return {
            'total_records': total_records,
            'valid_records': valid_records,
            'invalid_records': invalid_records
        }
    
    def _process_segment_file(self, df, uploaded_file):
        """处理分段信息文件"""
        from ..models import Segment
        
        total_records = len(df)
        valid_records = 0
        invalid_records = 0
        
        for index, row in df.iterrows():
            try:
                # 提取数据
                id = row.get('序号', index + 1)
                ship_number = row.get('船号', "")
                block_number = row.get('分段号', "")
                shape = row.get('分段类型', "")
                type = row.get('分段类型', "")
                length = row.get('长', 0)
                width = row.get('宽', 0)
                height = row.get('高度', 0)
                weight = row.get('分段重量', 0)
                base_start = row.get('上胎日期')
                building_period = row.get('胎位周期', 0)
                output_value = row.get('分段产出', 0)
                area = row.get('投影面积', 0)
                earliest_start = row.get('最早开工时间')
                latest_start = row.get('最晚开工时间')
                placement_type = row.get('可放置分段类型', "")
                
                # 处理时间字段
                if isinstance(base_start, str):
                    base_start = pd.to_datetime(base_start)
                if isinstance(earliest_start, str):
                    earliest_start = pd.to_datetime(earliest_start)
                if isinstance(latest_start, str):
                    latest_start = pd.to_datetime(latest_start)
                
                # 创建或更新分段对象
                segment, created = Segment.objects.update_or_create(
                    block_number=block_number,
                    ship_number=ship_number,
                    defaults={
                        'shape': shape,
                        'type': type,
                        'length': length,
                        'width': width,
                        'height': height,
                        'weight': weight,
                        'base_start': base_start,
                        'building_period': building_period,
                        'output_value': output_value,
                        'area': area,
                        'earliest_start': earliest_start,
                        'latest_start': latest_start,
                        'placement_type': placement_type,
                    }
                )
                
                valid_records += 1
                
            except Exception as e:
                invalid_records += 1
                print(f"处理分段信息第{index+1}行失败: {e}")
        
        return {
            'total_records': total_records,
            'valid_records': valid_records,
            'invalid_records': invalid_records
        }
    
    def _process_init_position_file(self, df, uploaded_file):
        """处理初始胎位信息文件"""
        # 这里可以添加初始胎位信息的处理逻辑
        # 暂时返回基本统计信息
        return {
            'total_records': len(df),
            'valid_records': len(df),
            'invalid_records': 0
        }
    
    def run_basic_scheduling(self, scheduling_result, use_database=False):
        """
        运行基础调度算法 (基于 rules_schedule.py)
        
        Args:
            scheduling_result: SchedulingResult实例
            use_database: 是否从数据库读取数据，默认False使用文件
        
        Returns:
            dict: 调度结果
        """
        try:
            # 开始处理
            scheduling_result.start_processing()
            
            # 根据参数选择数据源
            if use_database:
                segments, mold_positions, earliest_time = self.get_data_from_database(scheduling_result)
            else:
                segments, mold_positions, earliest_time = input_info()
            
            # 创建调度系统
            scheduler = SchedulingSystem(segments, mold_positions)
            
            # 执行调度
            scheduler.schedule_segments(rule=scheduling_result.rule)
            
            # 导出结果
            result_name = f"basic_{scheduling_result.id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}"
            max_makespan, max_finish_time = scheduler.export_to_excel(result_name)
            
            # 更新调度结果
            result_file_path = f'数据导出/scheduling_results{result_name}.xlsx'
            
            scheduling_result.complete_processing(
                result_file_path=result_file_path,
                total_segments=len(segments),
                scheduled_segments=len(scheduler.scheduled_segments),
                abnormal_segments=len(scheduler.abnormal_segments),
                max_makespan=max_makespan,
                max_finish_time=max_finish_time
            )
            
            # 返回结果数据
            return {
                'success': True,
                'algorithm_type': 'basic',
                'data_source': 'database' if use_database else 'file',
                'scheduled_segments': len(scheduler.scheduled_segments),
                'abnormal_segments': len(scheduler.abnormal_segments),
                'max_makespan': max_makespan,
                'result_file_path': result_file_path
            }
            
        except Exception as e:
            error_message = f"基础调度算法执行失败: {str(e)}\n{traceback.format_exc()}"
            scheduling_result.fail_processing(error_message)
            raise Exception(error_message)
    
    def run_enhanced_scheduling(self, scheduling_result, dqn_params=None, use_database=False):
        """
        运行增强学习调度算法 (基于 main_CGDQN_pytorch_balance.py)
        
        Args:
            scheduling_result: SchedulingResult实例
            dqn_params: DQN算法参数
            use_database: 是否从数据库读取数据，默认False使用文件
        
        Returns:
            dict: 调度结果
        """
        try:
            # 开始处理
            scheduling_result.start_processing()
            
            # 设置默认参数
            if dqn_params is None:
                dqn_params = {
                    'episodes': 10,
                    'batch_size': 32,
                    'epsilon': 1.0,
                    'epsilon_min': 0.01,
                    'epsilon_decay': 0.995,
                    'learning_rate': 0.001,
                    'gamma': 0.95,
                    'memory_size': 2000
                }
            
            # 根据参数选择数据源
            if use_database:
                segments, mold_positions, earliest_time = self.get_data_from_database(scheduling_result)
            else:
                segments, mold_positions, earliest_time = input_info()
            
            # 创建增强学习环境
            env = SchedulingEnvironment(segments, mold_positions)
            
            # 创建DQN智能体
            state_size = env._get_state_size()
            action_size = env._get_action_size()
            agent = DQNAgent(state_size, action_size)
            
            # 训练DQN智能体
            best_makespan = float('inf')
            best_scheduler = None
            
            for episode in range(dqn_params['episodes']):
                state = env.reset()
                total_reward = 0
                
                while True:
                    # 选择动作
                    action = agent.act(state, env.get_suitable_segments(env.mold_positions[0], env.segments))
                    
                    # 执行动作
                    next_state, reward, done, info = env.step(env.mold_positions[0], action)
                    
                    # 存储经验
                    agent.remember(state, action, reward, next_state, done)
                    
                    state = next_state
                    total_reward += reward
                    
                    if done:
                        break
                
                # 训练智能体
                if len(agent.memory) > dqn_params['batch_size']:
                    agent.replay(dqn_params['batch_size'])
                
                # 更新epsilon
                if agent.epsilon > dqn_params['epsilon_min']:
                    agent.epsilon *= dqn_params['epsilon_decay']
                
                # 记录最佳结果
                current_makespan = env.calculate_global_reward()
                if current_makespan < best_makespan:
                    best_makespan = current_makespan
                    best_scheduler = env.copy()
            
            # 使用最佳调度结果
            if best_scheduler:
                scheduler = best_scheduler
            else:
                scheduler = env
            
            # 导出结果
            result_name = f"enhanced_{scheduling_result.id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}"
            max_makespan, max_finish_time = scheduler.export_to_excel(result_name)
            
            # 更新调度结果
            result_file_path = f'数据导出/scheduling_results{result_name}.xlsx'
            
            scheduling_result.complete_processing(
                result_file_path=result_file_path,
                total_segments=len(segments),
                scheduled_segments=len(scheduler.scheduled_segments),
                abnormal_segments=len(scheduler.abnormal_segments),
                max_makespan=max_makespan,
                max_finish_time=max_finish_time
            )
            
            # 返回结果数据
            return {
                'success': True,
                'algorithm_type': 'enhanced',
                'data_source': 'database' if use_database else 'file',
                'scheduled_segments': len(scheduler.scheduled_segments),
                'abnormal_segments': len(scheduler.abnormal_segments),
                'max_makespan': max_makespan,
                'result_file_path': result_file_path,
                'training_info': {
                    'episodes': dqn_params['episodes'],
                    'best_makespan': best_makespan,
                    'final_epsilon': agent.epsilon
                }
            }
            
        except Exception as e:
            error_message = f"增强学习调度算法执行失败: {str(e)}\n{traceback.format_exc()}"
            scheduling_result.fail_processing(error_message)
            raise Exception(error_message)
    
    def run_custom_scheduling(self, scheduling_result, custom_params=None, use_database=False):
        """
        运行自定义调度算法 (组合多种算法)
        
        Args:
            scheduling_result: SchedulingResult实例
            custom_params: 自定义参数
            use_database: 是否从数据库读取数据，默认False使用文件
        
        Returns:
            dict: 调度结果
        """
        try:
            # 开始处理
            scheduling_result.start_processing()
            
            # 设置默认参数
            if custom_params is None:
                custom_params = {
                    'use_basic': True,
                    'use_enhanced': True,
                    'compare_results': True,
                    'optimization_level': 'medium'
                }
            
            results = {}
            
            # 运行基础算法
            if custom_params.get('use_basic', True):
                basic_result = self.run_basic_scheduling(scheduling_result, use_database=use_database)
                results['basic'] = basic_result
            
            # 运行增强学习算法
            if custom_params.get('use_enhanced', True):
                enhanced_result = self.run_enhanced_scheduling(scheduling_result, use_database=use_database)
                results['enhanced'] = enhanced_result
            
            # 比较结果并选择最佳
            if custom_params.get('compare_results', True) and len(results) > 1:
                best_algorithm = min(results.keys(), 
                                   key=lambda x: results[x].get('max_makespan', float('inf')))
                best_result = results[best_algorithm]
            else:
                best_result = list(results.values())[0]
            
            # 返回最佳结果
            return {
                'success': True,
                'algorithm_type': 'custom',
                'data_source': 'database' if use_database else 'file',
                'all_results': results,
                'best_result': best_result,
                'scheduled_segments': best_result['scheduled_segments'],
                'abnormal_segments': best_result['abnormal_segments'],
                'max_makespan': best_result['max_makespan'],
                'result_file_path': best_result['result_file_path']
            }
            
        except Exception as e:
            error_message = f"自定义调度算法执行失败: {str(e)}\n{traceback.format_exc()}"
            scheduling_result.fail_processing(error_message)
            raise Exception(error_message)
    
    def run_segment_scheduling(self, scheduling_result, use_database=False):
        """
        运行分段调度算法 (主入口函数)
        
        Args:
            scheduling_result: SchedulingResult实例
            use_database: 是否从数据库读取数据，默认False使用文件
        
        Returns:
            dict: 调度结果
        """
        algorithm_type = scheduling_result.algorithm_type.lower()
        
        if algorithm_type == 'schedulingsystem' or algorithm_type == 'basic':
            return self.run_basic_scheduling(scheduling_result, use_database=use_database)
        elif algorithm_type == 'enhanced' or algorithm_type == 'dqn':
            return self.run_enhanced_scheduling(scheduling_result, use_database=use_database)
        elif algorithm_type == 'custom':
            return self.run_custom_scheduling(scheduling_result, use_database=use_database)
        else:
            # 默认使用基础算法
            return self.run_basic_scheduling(scheduling_result, use_database=use_database)
    
    def get_algorithm_info(self):
        """获取算法信息"""
        return {
            'available_algorithms': [
                {
                    'name': 'SchedulingSystem',
                    'description': '基础调度算法',
                    'file': 'rules_schedule.py',
                    'features': ['成对分段调度', '组合分段调度', '普通分段调度']
                },
                {
                    'name': 'Enhanced DQN',
                    'description': '增强学习调度算法',
                    'file': 'main_CGDQN_pytorch_balance.py',
                    'features': ['深度Q网络', '强化学习', '自适应调度']
                },
                {
                    'name': 'Custom',
                    'description': '自定义组合算法',
                    'file': 'algorithm_service.py',
                    'features': ['多算法比较', '结果优化', '参数调优']
                }
            ],
            'input_files': [
                {
                    'name': 'input.py',
                    'description': '数据输入处理',
                    'functions': ['input_info', 'BuildMold', 'InitialPosition', 'read_segments']
                }
            ]
        }
    
    def validate_input_data(self, segments, mold_positions):
        """验证输入数据"""
        errors = []
        
        # 验证分段数据
        for segment in segments:
            if not segment.block_number:
                errors.append(f"分段缺少分段号: {segment.id}")
            if segment.length <= 0 or segment.width <= 0:
                errors.append(f"分段尺寸无效: {segment.block_number}")
            if segment.building_period <= 0:
                errors.append(f"建造周期无效: {segment.block_number}")
        
        # 验证胎位数据
        for position in mold_positions:
            if not position.position_ID:
                errors.append(f"胎位缺少编号: {position.id}")
            if position.length <= 0 or position.width <= 0:
                errors.append(f"胎位尺寸无效: {position.position_ID}")
            if position.load_capacity <= 0:
                errors.append(f"起重能力无效: {position.position_ID}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }


# 创建全局实例
algorithm_service = AlgorithmService()

# 导出函数接口
def process_uploaded_file(uploaded_file):
    """处理上传文件"""
    return algorithm_service.process_uploaded_file(uploaded_file)

def run_segment_scheduling(scheduling_result, use_database=False):
    """运行分段调度算法"""
    return algorithm_service.run_segment_scheduling(scheduling_result, use_database=use_database)

def get_scheduling_statistics():
    """获取调度统计信息"""
    from ..models import SchedulingResult, Segment, MoldPosition
    
    total_schedules = SchedulingResult.objects.count()
    completed_schedules = SchedulingResult.objects.filter(status='completed').count()
    total_segments = Segment.objects.count()
    total_positions = MoldPosition.objects.count()
    
    return {
        'total_schedules': total_schedules,
        'completed_schedules': completed_schedules,
        'total_segments': total_segments,
        'total_positions': total_positions
    }

def get_algorithm_info():
    """获取算法信息"""
    return algorithm_service.get_algorithm_info()

def run_quick_scheduling_from_database(algorithm_type='basic', rule='responses_area_position and least_area_position'):
    """
    从数据库快速运行调度算法（无需创建SchedulingResult记录）
    
    Args:
        algorithm_type: 算法类型 ('basic', 'enhanced', 'custom')
        rule: 调度规则（仅基础算法使用）
    
    Returns:
        dict: 调度结果
    """
    try:
        # 创建临时的SchedulingResult对象用于记录
        from ..models import SchedulingResult
        temp_result = SchedulingResult.objects.create(
            name=f"快速调度_{timezone.now().strftime('%Y%m%d_%H%M%S')}",
            description=f"从数据库直接调度的{algorithm_type}算法",
            algorithm_type=algorithm_type,
            rule=rule,
            status='pending'
        )
        
        # 运行调度算法
        result = algorithm_service.run_segment_scheduling(temp_result, use_database=True)
        
        # 删除临时记录
        temp_result.delete()
        
        return result
        
    except Exception as e:
        error_message = f"快速调度失败: {str(e)}\n{traceback.format_exc()}"
        raise Exception(error_message) 